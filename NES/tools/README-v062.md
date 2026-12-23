# tools/ - notes for v0.6.2 (2026-12-17)

## Option bytes moved in v0.6.2 (read this before running any test)
v0.6.1 and earlier keep the Fair Knight options in `$07FA` (FK_SET) and `$07FB` (FK_PRESET). The original game's scroll column buffer overwrites them in stage 2 towers and the stage 3 cave climb (bug F1). **v0.6.2 keeps them at `$06D4` (FK_SET) and `$06D5` (FK_PRESET).**

- `emu.py` is now the T1 version (`tests-v062b/w/emu_fk.py`): `Emu` objects get `e.fks` / `e.fkp` = the option addresses of the ROM that was loaded (detected from bank 2 code; clean ROM, v0.6.1 and older give `$07FA/$07FB`, v0.6.2 gives `$06D4/$06D5`). The previous file is `emu.py.bak-v061`.
- Tools that use `e.fks` / `e.fkp` work on both. Tools that hard-code `0x7FA` / `0x7FB` (or `$07FA/B`) read and write the WRONG bytes on a v0.6.2 ROM and silently give meaningless results. **Do not use these on v0.6.2 without an adapted copy** (the adapted copies used for the v0.6.2 verification are in `quickstand-work/tests-v062b/w/{t,tc,tr,ts,tools}`, made by `adapt.py`, see `adapt.log`):
  - `tools/bot.py`
  - `tools/spawnlog.py`
  - `tools/stagesel.py`
  - `tools/t_air.py`
  - `tools/t_classic.py`
  - `tools/t_endgame.py`
  - `tools/t_endgame2.py`
  - `tools/t_f191.py`
  - `tools/t_fps_jump.py`
  - `tools/t_fps_landing.py`
  - `tools/t_fps_offnt.py`
  - `tools/t_fps_offpic.py`
  - `tools/t_fps_opt.py`
  - `tools/t_fps_parity.py`
  - `tools/t_fps_sweep_a.py`
  - `tools/t_fps_sweep_lib.py`
  - `tools/t_fs_dist.py`
  - `tools/t_fs_firsthit.py`
  - `tools/t_fs_lag.py`
  - `tools/t_fs_t0.py`
  - `tools/t_fs_tel.py`
  - `tools/t_fs_tel2.py`
  - `tools/t_fs_tel4.py`
  - `tools/t_hit.py`
  - `tools/t_ladder.py`
  - `tools/t_menu.py`
  - `tools/t_menu3.py`
  - `tools/t_menu4.py`
  - `tools/t_menu5.py`
  - `tools/t_opt.py`
  - `tools/t_orig.py`
  - `tools/t_pal_survey.py`
  - `tools/t_play.py`
  - `tools/t_play3.py`
  - `tools/t_play5.py`
  - `tools/t_secrets.py`
- Same problem outside `tools/` (originals untouched): `merge-work/tools-merge.tgz` (`par.py`, `tc/t_endgame*.py`, ...), `merge-work/REVIEW/tools/rv_raft.py` and other `rv_*.py`, `merge-work/tools-rc2/*`, `quickstand-work/tools-v062.tgz` (`qs_opt`, `par_qs.py`, ...). Use the adapted copies in `quickstand-work/tests-v062b/w/` or change the address to `e.fks` / `e.fkp`.
- Any NEW tool: use `e.fks` / `e.fkp`, never a literal address. Also never use `$07D8-$07FF` for new RAM (the column buffer writes there).
- Stack checks: `rv_stack.py` only (never `t_col_stack.py` / `t_fps_stackwatch.py`).
