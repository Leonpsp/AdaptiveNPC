# AdaptiveNPC – Four-Guard AI Update

## Included changes

- Added two inside guards and retained the two outside guards.
- Added line-of-sight perception with wall and closed-gate occlusion.
- Outside guards do not treat a player approaching from outside as an intruder.
- An unauthorized player crossing to the castle's inner side can be spotted by an inside guard; that report immediately alerts the shared squad.
- Successful bribery of the outside guards authorizes gate passage. Blowing a wall breach cancels that authorization.
- Guards cannot path through intact wall tiles or a closed gate.
- Guards prefer a bomb-created breach; if no route exists, they open the gate to pursue. A gate opened by guards does not authorize the player to use it.
- Each guard has an individual backup-call value. It begins low and rises with player combat evidence, squad casualties, and the guard's caution. Guards periodically make a probabilistic call while the squad is hostile.
- Split rendering into character, gate, world, and UI modules. Split guard perception, navigation, combat, threat assessment, and backup decisions into separate modules.

## Apply

Extract the ZIP into the existing `D:\AdaptiveNPC` folder and allow the updated files to replace their matching files. The ZIP contains `src`, a new test file, the project metadata, `.gitignore`, and these notes. It does not include `.venv` or generated caches.

Then run in PowerShell:

```powershell
.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
python -m npc_ai.main
```

## Current scope

A backup call is recorded in squad memory and displayed in the panel. Actual reinforcement NPC spawning is not implemented in this update.
