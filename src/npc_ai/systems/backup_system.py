from npc_ai.config import BACKUP_CHECK_INTERVAL
from npc_ai.systems.threat_assessment import ThreatAssessment


class BackupSystem:
    """Each surviving guard independently estimates whether help is needed."""
    def __init__(self, interval=BACKUP_CHECK_INTERVAL):
        self.interval = interval
        self.next_check = 0

    def update(self, guards, squad_memory, threat_assessment, current_time, rng,
               allow_call=True, bandits=None):
        living = [g for g in guards if g.is_alive]
        bandits = bandits or []
        for guard in guards:
            value = threat_assessment.backup_value_for(
                guard, squad_memory, living, bandits
            )
            guard.backup_call_value = value
            squad_memory.update_backup_value(guard.npc_id, value)

        if (not allow_call or squad_memory.backup_requested or not living
                or current_time < self.next_check):
            return None
        self.next_check = current_time + self.interval

        candidates = sorted(living, key=lambda g: g.backup_call_value, reverse=True)
        for guard in candidates:
            if rng.random() < guard.backup_call_value:
                squad_memory.request_backup(guard.npc_id)
                return guard.npc_id
        return None
