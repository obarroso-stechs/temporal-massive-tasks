from datetime import timedelta

from temporalio import workflow
from temporalio.common import RetryPolicy

with workflow.unsafe.imports_passed_through():
    from temporal.activities.firmware_activities import trigger_firmware_download
    from temporal.activities.common_activities import verify_device_exists
    from temporal.models import (
        FirmwareDownloadInput,
        FirmwareUpdateResult,
        UpdateFirmware,
    )


@workflow.defn
class FirmwareUpdateChildWorkflow:
    """Workflow hijo: actualiza firmware en un solo dispositivo.

    Paso 1 → verify_device_exists   (valida que el serialNumber existe en el ACS)
    Paso 2 → trigger_firmware_download (descarga firmware al dispositivo)
    """

    def __init__(self) -> None:
        self._paused = False

    @workflow.signal
    def pause(self) -> None:
        self._paused = True

    @workflow.signal
    def resume(self) -> None:
        self._paused = False

    @workflow.run
    async def run(self, input: UpdateFirmware) -> FirmwareUpdateResult:
        # Paso 1: verificar que el serial number corresponde a un equipo registrado
        serial_number = await workflow.execute_activity(
            verify_device_exists,
            input.serialNumber,
            start_to_close_timeout=timedelta(seconds=30),
            retry_policy=RetryPolicy(maximum_attempts=5),
        )

        # Pause point between activities
        await workflow.wait_condition(lambda: not self._paused)

        # Paso 2: disparar descarga de firmware al dispositivo
        activity_timeouts = input.config.activity
        retry_configuration = input.config.retry
        result = await workflow.execute_activity(
            trigger_firmware_download,
            FirmwareDownloadInput(
                serial_number=serial_number,
                filename=input.filename,
            ),
            start_to_close_timeout=activity_timeouts.start_to_close_timeout,
            schedule_to_start_timeout=activity_timeouts.schedule_to_start_timeout,
            heartbeat_timeout=activity_timeouts.heartbeat_timeout,
            retry_policy=RetryPolicy(
                initial_interval=retry_configuration.initial_interval,
                backoff_coefficient=retry_configuration.backoff_coefficient,
                maximum_interval=retry_configuration.maximum_interval,
                maximum_attempts=retry_configuration.maximum_attempts,
            ),
        )
        return result
