"""Automation Engine for rule-based automation."""
import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, time, timedelta
from croniter import croniter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.automation import Automation, AutomationExecution, ExecutionStatus
from app.models.device import Device
from app.models.event import Event
from app.database import async_session_maker
from app.config import config

logger = logging.getLogger(__name__)


class AutomationEngine:
    """Automation engine for executing rules and automations."""

    def __init__(self, device_manager, mqtt_handler):
        self.device_manager = device_manager
        self.mqtt_handler = mqtt_handler
        self.automations: Dict[int, Automation] = {}
        self.running = False
        self.scheduled_tasks: Dict[int, asyncio.Task] = {}

    async def initialize(self):
        """Initialize automation engine."""
        logger.info("Initializing Automation Engine")

        # Load automations from database
        await self.load_automations()

        # Start automation scheduler
        await self.start()

        logger.info(f"Automation Engine initialized with {len(self.automations)} automations")

    async def load_automations(self):
        """Load automations from database."""
        async with async_session_maker() as session:
            result = await session.execute(select(Automation).where(Automation.enabled == True))
            automations = result.scalars().all()

            for automation in automations:
                self.automations[automation.id] = automation
                # Schedule if has time-based triggers
                await self.schedule_automation(automation)

            logger.info(f"Loaded {len(automations)} enabled automations")

    async def start(self):
        """Start automation engine."""
        if self.running:
            return

        self.running = True
        logger.info("Automation Engine started")

        # Start monitoring for device state changes
        self.mqtt_handler.subscribe("home/devices/+/state", self._on_device_state_change)

    async def stop(self):
        """Stop automation engine."""
        self.running = False

        # Cancel scheduled tasks
        for task in self.scheduled_tasks.values():
            task.cancel()

        self.scheduled_tasks.clear()
        logger.info("Automation Engine stopped")

    def _on_device_state_change(self, topic: str, data: Dict[str, Any]):
        """Handle device state change from MQTT."""
        # Extract device_id from topic
        parts = topic.split('/')
        if len(parts) >= 3:
            device_id = parts[2]

            # Trigger automations based on device state
            asyncio.create_task(self.trigger_device_state_automations(device_id, data))

    async def trigger_device_state_automations(self, device_id: str, state: Dict[str, Any]):
        """Trigger automations based on device state changes."""
        for automation in self.automations.values():
            if not automation.enabled:
                continue

            # Check if automation has device state triggers
            for trigger in automation.triggers:
                if trigger.get('type') == 'device_state':
                    trigger_device_id = trigger.get('device_id')

                    if trigger_device_id == device_id:
                        # Check if state matches trigger conditions
                        if self._check_state_match(state, trigger.get('state', {})):
                            await self.execute_automation(automation, trigger_data={
                                'trigger_type': 'device_state',
                                'device_id': device_id,
                                'state': state
                            })

    def _check_state_match(self, current_state: Dict, trigger_state: Dict) -> bool:
        """Check if current state matches trigger state conditions."""
        for key, value in trigger_state.items():
            if key not in current_state:
                return False

            current_value = current_state[key]

            # Handle different comparison types
            if isinstance(value, dict):
                operator = value.get('operator', 'eq')
                compare_value = value.get('value')

                if operator == 'eq' and current_value != compare_value:
                    return False
                elif operator == 'ne' and current_value == compare_value:
                    return False
                elif operator == 'gt' and not (current_value > compare_value):
                    return False
                elif operator == 'lt' and not (current_value < compare_value):
                    return False
                elif operator == 'gte' and not (current_value >= compare_value):
                    return False
                elif operator == 'lte' and not (current_value <= compare_value):
                    return False
            else:
                if current_value != value:
                    return False

        return True

    async def schedule_automation(self, automation: Automation):
        """Schedule time-based automation."""
        for trigger in automation.triggers:
            if trigger.get('type') == 'time':
                task = asyncio.create_task(self._schedule_time_trigger(automation, trigger))
                self.scheduled_tasks[automation.id] = task

    async def _schedule_time_trigger(self, automation: Automation, trigger: Dict):
        """Schedule time-based trigger."""
        try:
            # Support cron expressions
            if 'cron' in trigger:
                cron_expr = trigger['cron']
                cron = croniter(cron_expr, datetime.now())

                while self.running and automation.enabled:
                    next_run = cron.get_next(datetime)
                    wait_seconds = (next_run - datetime.now()).total_seconds()

                    if wait_seconds > 0:
                        await asyncio.sleep(wait_seconds)

                    if automation.enabled:
                        await self.execute_automation(automation, trigger_data={
                            'trigger_type': 'time',
                            'cron': cron_expr,
                            'time': datetime.now().isoformat()
                        })

            # Support specific time
            elif 'at' in trigger:
                time_str = trigger['at']
                trigger_time = datetime.strptime(time_str, '%H:%M').time()

                while self.running and automation.enabled:
                    now = datetime.now()
                    trigger_datetime = datetime.combine(now.date(), trigger_time)

                    if trigger_datetime < now:
                        # Schedule for tomorrow
                        trigger_datetime = datetime.combine(
                            now.date() + timedelta(days=1),
                            trigger_time
                        )

                    wait_seconds = (trigger_datetime - now).total_seconds()
                    await asyncio.sleep(wait_seconds)

                    if automation.enabled:
                        await self.execute_automation(automation, trigger_data={
                            'trigger_type': 'time',
                            'time': time_str
                        })

        except Exception as e:
            logger.error(f"Error in time-based trigger for automation {automation.id}: {e}")

    async def execute_automation(self, automation: Automation, trigger_data: Dict = None):
        """Execute an automation."""
        start_time = datetime.now()

        # Create execution record
        async with async_session_maker() as session:
            execution = AutomationExecution(
                automation_id=automation.id,
                status=ExecutionStatus.RUNNING,
                trigger_data=trigger_data or {},
                started_at=start_time.isoformat()
            )

            session.add(execution)
            await session.commit()
            await session.refresh(execution)
            execution_id = execution.id

        logger.info(f"Executing automation: {automation.name} (ID: {automation.id})")

        execution_log = []

        try:
            # Check conditions
            if automation.conditions:
                conditions_met = await self._check_conditions(automation.conditions)
                execution_log.append({
                    'step': 'conditions_check',
                    'result': conditions_met,
                    'timestamp': datetime.now().isoformat()
                })

                if not conditions_met:
                    logger.info(f"Automation {automation.name} conditions not met")
                    await self._update_execution(
                        execution_id,
                        ExecutionStatus.SUCCESS,
                        execution_log,
                        start_time,
                        "Conditions not met"
                    )
                    return

            # Execute actions
            for i, action in enumerate(automation.actions):
                try:
                    result = await self._execute_action(action)
                    execution_log.append({
                        'step': f'action_{i}',
                        'action_type': action.get('type'),
                        'result': result,
                        'timestamp': datetime.now().isoformat()
                    })

                    logger.debug(f"Action {i} completed: {action.get('type')}")

                except Exception as e:
                    logger.error(f"Error executing action {i}: {e}")
                    execution_log.append({
                        'step': f'action_{i}',
                        'action_type': action.get('type'),
                        'error': str(e),
                        'timestamp': datetime.now().isoformat()
                    })

                    # Continue or stop based on configuration
                    if automation.mode != 'queued':
                        raise

            # Mark as success
            await self._update_execution(
                execution_id,
                ExecutionStatus.SUCCESS,
                execution_log,
                start_time
            )

            logger.info(f"Automation {automation.name} executed successfully")

        except Exception as e:
            logger.error(f"Error executing automation {automation.name}: {e}")

            await self._update_execution(
                execution_id,
                ExecutionStatus.FAILED,
                execution_log,
                start_time,
                str(e)
            )

    async def _check_conditions(self, conditions: List[Dict]) -> bool:
        """Check if all conditions are met."""
        for condition in conditions:
            condition_type = condition.get('type')

            if condition_type == 'device_state':
                device_id = condition.get('device_id')
                expected_state = condition.get('state', {})

                device = await self.device_manager.get_device(device_id)
                if not device:
                    return False

                if not self._check_state_match(device.state, expected_state):
                    return False

            elif condition_type == 'time':
                # Check time-based conditions
                if not self._check_time_condition(condition):
                    return False

            elif condition_type == 'sun':
                # Check sun-based conditions (sunrise/sunset)
                if not await self._check_sun_condition(condition):
                    return False

        return True

    def _check_time_condition(self, condition: Dict) -> bool:
        """Check time-based condition."""
        now = datetime.now()

        if 'after' in condition:
            after_time = datetime.strptime(condition['after'], '%H:%M').time()
            if now.time() < after_time:
                return False

        if 'before' in condition:
            before_time = datetime.strptime(condition['before'], '%H:%M').time()
            if now.time() > before_time:
                return False

        if 'weekday' in condition:
            weekdays = condition['weekday']
            if isinstance(weekdays, str):
                weekdays = [weekdays]
            if now.strftime('%A').lower() not in [d.lower() for d in weekdays]:
                return False

        return True

    async def _check_sun_condition(self, condition: Dict) -> bool:
        """Check sun-based condition."""
        # This would require sun position calculation based on location
        # For now, return True
        return True

    async def _execute_action(self, action: Dict) -> Any:
        """Execute a single action."""
        action_type = action.get('type')

        if action_type == 'device_control':
            device_id = action.get('device_id')
            command = action.get('command')
            parameters = action.get('parameters', {})

            result = await self.device_manager.send_command(device_id, command, parameters)
            return {'success': result}

        elif action_type == 'scene':
            scene_id = action.get('scene_id')
            # Execute scene
            # TODO: Implement scene execution
            return {'success': True}

        elif action_type == 'delay':
            delay_seconds = action.get('seconds', 0)
            await asyncio.sleep(delay_seconds)
            return {'success': True}

        elif action_type == 'webhook':
            url = action.get('url')
            method = action.get('method', 'POST')
            data = action.get('data', {})

            # Send webhook
            import httpx
            async with httpx.AsyncClient() as client:
                if method == 'POST':
                    response = await client.post(url, json=data)
                else:
                    response = await client.get(url, params=data)

                return {'success': response.status_code < 400, 'status_code': response.status_code}

        elif action_type == 'notification':
            # Send notification
            message = action.get('message')
            logger.info(f"Notification: {message}")
            return {'success': True}

        else:
            logger.warning(f"Unknown action type: {action_type}")
            return {'success': False}

    async def _update_execution(
        self,
        execution_id: int,
        status: ExecutionStatus,
        execution_log: List[Dict],
        start_time: datetime,
        error_message: str = None
    ):
        """Update execution record."""
        async with async_session_maker() as session:
            result = await session.execute(
                select(AutomationExecution).where(AutomationExecution.id == execution_id)
            )
            execution = result.scalar_one_or_none()

            if execution:
                execution.status = status
                execution.execution_log = execution_log
                execution.completed_at = datetime.now().isoformat()
                execution.duration_ms = int((datetime.now() - start_time).total_seconds() * 1000)

                if error_message:
                    execution.error_message = error_message

                await session.commit()

    async def create_automation(self, automation_data: Dict) -> Automation:
        """Create a new automation."""
        async with async_session_maker() as session:
            automation = Automation(**automation_data)
            session.add(automation)
            await session.commit()
            await session.refresh(automation)

            if automation.enabled:
                self.automations[automation.id] = automation
                await self.schedule_automation(automation)

            logger.info(f"Created automation: {automation.name}")
            return automation

    async def update_automation(self, automation_id: int, automation_data: Dict) -> Optional[Automation]:
        """Update an automation."""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Automation).where(Automation.id == automation_id)
            )
            automation = result.scalar_one_or_none()

            if automation:
                for key, value in automation_data.items():
                    setattr(automation, key, value)

                await session.commit()
                await session.refresh(automation)

                # Update in-memory cache
                if automation.enabled:
                    self.automations[automation.id] = automation
                    # Reschedule if needed
                    if automation.id in self.scheduled_tasks:
                        self.scheduled_tasks[automation.id].cancel()
                    await self.schedule_automation(automation)
                elif automation.id in self.automations:
                    del self.automations[automation.id]

                logger.info(f"Updated automation: {automation.name}")
                return automation

            return None

    async def delete_automation(self, automation_id: int):
        """Delete an automation."""
        async with async_session_maker() as session:
            result = await session.execute(
                select(Automation).where(Automation.id == automation_id)
            )
            automation = result.scalar_one_or_none()

            if automation:
                await session.delete(automation)
                await session.commit()

                # Remove from cache and cancel scheduled tasks
                if automation_id in self.automations:
                    del self.automations[automation_id]

                if automation_id in self.scheduled_tasks:
                    self.scheduled_tasks[automation_id].cancel()
                    del self.scheduled_tasks[automation_id]

                logger.info(f"Deleted automation ID: {automation_id}")

    async def trigger_manual(self, automation_id: int):
        """Manually trigger an automation."""
        if automation_id in self.automations:
            automation = self.automations[automation_id]
            await self.execute_automation(automation, trigger_data={
                'trigger_type': 'manual',
                'timestamp': datetime.now().isoformat()
            })
        else:
            logger.warning(f"Automation {automation_id} not found")


# Note: This will be initialized with device_manager and mqtt_handler in main.py
automation_engine = None
