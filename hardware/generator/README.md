# Plan C generator

`generate_project.py` is authoritative for component definitions, schematic
generation and net assignments. The checked-in PCB contains a manually reviewed
placement and must not be regenerated wholesale.

Run with the Python interpreter bundled with KiCad 10. Schematic-only
regeneration preserves the PCB placement:

```powershell
$env:PIRASTER_SCHEMATIC_ONLY = "1"
$env:PIRASTER_SKIP_BOM = "1"
python generate_project.py
```

Validation tools:

```powershell
python sync_board_nets.py
python compare_board_schematic.py
```

`apply_*.py` files document the targeted, placement-preserving migrations used
to reach the checked-in board. They are historical migration helpers; do not
apply them again to the final board.
