import json, sys
OUT = sys.argv[1]
V4 = "NES/builds/Fair Knight NES v0.6.4 - jump height/Ghosts'n Goblins (USA) [Fair Knight NES v0.6.4%s].nes"
V3 = "NES/builds/archived/Fair Knight NES v0.6.3 - air lance/Ghosts'n Goblins (USA) [Fair Knight NES v0.6.3%s].nes"
V2 = "NES/builds/archived/Fair Knight NES v0.6.2 - quickstand options-fix/Ghosts'n Goblins (USA) [Fair Knight NES v0.6.2%s].nes"
QB = "NES/quickstand-work/tests-v063/w/b/%s.nes"
nesb = {}
for key, flags, suf, md5, q, p in [
 ("x", [], "", "813cfe7b6cb25610442614f3674db8e2", "76f7d575990daacb82acff803dcedf7d", "2ad299d6e60505fec2b6033c9419a87a"),
 ("xcolours", ["--colours"], " --colours", "32432f008c93cd36f3d4b47b73c0e9a9", "05636b3da660a91cf6dafab6927dc0f9", "1c4ea2a735d27c0626949a5125f2e7d0"),
 ("xfps", ["--fps"], " --fps", "e79d9260ffb9cbca5a9569744b7d76e2", "4c569860932807a413a88a53961d17f6", "669a335f060c5b599c0a1cdb46dc35b8"),
 ("xfpsextrap", ["--fps-extrap"], " --fps-extrap", "233265a1d396dd76e43cc5ff6d473f9b", "f62d19d3792bae0f39834fe83c84bd10", "cdcae04606eb5612980dc036680813f6"),
 ("xfpscolours", ["--fps", "--colours"], " --fps --colours", "ddf87e30876a746fbfbcb8eaf70ce41e", "749b81255d791d79239a6557e5145ed0", "106860691a4ee25e987f97dd7c7206a9"),
 ("xfpsextrapcolours", ["--fps-extrap", "--colours"], " --fps-extrap --colours", "612366b93081d9f95dd903f2c7ac892e", "16330907ac8ecbd675d701c3f41dd310", "25566353e2744bc889f8d6d23acd2b69")]:
    nesb[key] = {"flags": flags, "md5": md5, "prebuilt": [V4 % suf]}
    nesb["q_" + key] = {"aux": True, "md5": q, "prebuilt": [V2 % suf], "note": "v0.6.2 ROM: glyph reference for the OPTIONS-screen OCR (al_opt/boot3/jh_opt). Delivered ROM, never built."}
    nesb["p_" + key] = {"aux": True, "md5": p, "prebuilt": [V3 % suf], "note": "v0.6.3 ROM: baseline for the JUMP HEIGHT 'hold == v0.6.3' and par_al lockstep tests. Delivered ROM, never built."}
nesb["nf"] = {"variant": "nofix", "flags": [], "md5": "b495940bd134e0f8c55f3c492c01aef8", "md5_pinned": False, "prebuilt": [QB % "nf"],
              "note": "raft-fix-removed CONTROL build (src-nf overlay: fk.inc fk.map hit_hop.s over NES/src). MD5 = built from NES/src v0.6.4 + overlay (2026-12-22). The prebuilt fallback (quickstand-work bench nf.nes) is the OLD v0.6.3-based control: only used when cc65 is missing."}
nesb["nffpscolours"] = {"variant": "nofix", "flags": ["--fps", "--colours"], "md5": "062e1d757f99a8c2efad7b34541bf2b7", "md5_pinned": False, "prebuilt": [QB % "nffpscolours"], "note": "as nf, --fps --colours"}

R = r"(?m)^\s*FAIL\b"
def T(id, plat, set_, builds, cmd, est, timeout, cwd=None, pass_=None, fail=None, known=None, env=None, desc="", summary=None, nes_aux=None, needs_py=None):
    t = {"id": id, "set": set_, "builds": builds, "cmd": cmd, "est_s": est, "timeout_s": timeout, "desc": desc}
    if cwd: t["cwd"] = cwd
    if pass_ is not None: t["pass"] = pass_
    if fail: t["fail"] = fail
    if known: t["known"] = known
    if env: t["env"] = env
    if summary: t["summary"] = summary
    if needs_py: t["needs_py"] = needs_py
    return t
P = lambda re, mn=1: {"re": re, "min": mn}
CHK = P(r"CHECKS \d+ FAILS 0 \[\]")
nes = []
def both(name, set_def, set_fc, cmd_def, cmd_fc, est, timeout, cwd, pass_, **kw):
    # cmd_* use {X} placeholder -> replaced by build key file
    nes.append(T("nes_%s_def" % name, "nes", set_def, ["x"], cmd_def, est, timeout, cwd, pass_, **kw))
    nes.append(T("nes_%s_fc" % name, "nes", set_fc, ["xfpscolours"], cmd_fc, est, timeout, cwd, pass_, **{k: v for k, v in kw.items() if k != "known_def"}))
# options / boot / persistence (tc)
nes += [
 T("nes_opt_qs_def", "nes", "quick", ["x"], "python3 qs_opt3.py ../b/x.nes 0 0", 5, 300, "tc", [CHK], desc="OPTIONS page cursor/rows/presets/QUICKSTAND bits (default build)"),
 T("nes_opt_qs_fc", "nes", "full", ["xfpscolours"], "python3 qs_opt3.py ../b/xfpscolours.nes 12 13", 8, 300, "tc", [CHK], desc="same, --fps --colours (rows 12/13 = FPS/COLOURS in v0.6.4)"),
 T("nes_opt_rc2_def", "nes", "quick", ["x"], "python3 rc2_opt.py ../b/x.nes 10 0 0", 3, 300, "tc", [P(r"FAILS: \[\]")], desc="FPS/COLOURS independent of presets/SELECT, ending flag clear"),
 T("nes_opt_rc2_fc", "nes", "full", ["xfpscolours"], "python3 rc2_opt.py ../b/xfpscolours.nes 13 12 13", 5, 300, "tc", [P(r"FAILS: \[\]")], desc="same, --fps --colours"),
 T("nes_opt_airlance_def", "nes", "quick", ["x", "q_x"], "python3 al_opt.py ../b/x.nes 11 0 0", 20, 600, "tc", [CHK], desc="AIR LANCE row (v0.6.4 layout, JUMP HEIGHT row 8; 34 checks): labels OCR'd from the screen, cycle, presets, CUSTOM, SELECT"),
 T("nes_opt_airlance_fc", "nes", "full", ["xfpscolours", "q_xfpscolours"], "python3 al_opt.py ../b/xfpscolours.nes 13 12 13", 25, 600, "tc", [CHK], desc="same, --fps --colours (37 checks)"),
 T("nes_persist_def", "nes", "quick", ["x"], "python3 qs_persist3.py ../b/x.nes", 10, 300, "tc", [P(r"\bOK\b \[")], desc="options survive title / game / game-over / re-open"),
 T("nes_persist_fc", "nes", "full", ["xfpscolours"], "python3 qs_persist3.py ../b/xfpscolours.nes", 10, 300, "tc", [P(r"\bOK\b \[")], desc="same, --fps --colours"),
 T("nes_pal_t2_fc", "nes", "full", ["xfpscolours"], "python3 t_col_t2.py ../b/xfpscolours.nes", 40, 600, "tc", [P(r"^PASS", 3)], env={"COLSRC": "src"}, desc="COLOURS palette RAM (--fps --colours)"),
 T("nes_pal_t11_fc", "nes", "full", ["xfpscolours"], "python3 t_col_t11.py ../b/xfpscolours.nes", 5, 300, "tc", [P(r"T11 \S+ PASS")], env={"COLSRC": "src"}, desc="COLOURS palette check T11"),
]
for key, nopt, fps, col in [("x", 11, 0, 0), ("xcolours", 12, 0, 1), ("xfps", 12, 1, 0), ("xfpsextrap", 12, 1, 0), ("xfpscolours", 13, 1, 1), ("xfpsextrapcolours", 13, 1, 1)]:
    nes.append(T("nes_boot_" + key, "nes", "quick" if key == "x" else "full", [key, "q_" + key],
                 "python3 boot3.py ../b/%s.nes %d %d %d boot_%s" % (key, nopt, fps, col, key), 10, 300, "tc", [P(r"^PASS")],
                 desc="power-on -> title -> OPTIONS rows (OCR, v0.6.4: 11-13 rows incl. JUMP HEIGHT) -> AIR LANCE = ALIGN, JUMP HEIGHT = VARIABLE"))
# t dir
F1 = "sec3_rand,sec8_walk,sec3_walk,sec8_rand,sec2_clear,sec7_clear,sec3_clear,sec8_clear"
for nm, key, sets, set_ in [("def_def", "x", "00 00 00", "quick"), ("def_nondef", "x", "03 34 03", "full"), ("fc_def", "xfpscolours", "00 00 00", "full"),
                            ("fc_nondef", "xfpscolours", "03 34 03", "full"), ("fc_nondef7", "xfpscolours", "03 34 07", "full")]:
    nes.append(T("nes_f1_" + nm, "nes", set_, [key], "python3 f1_repro3.py %s.nes %s %s" % (key, F1, sets), 60, 900, "t", [P(r"^PASS", 8)],
                 desc="F1 regression: options bytes at $06D4/$06D5/$071E not clobbered by the scroll buffer in stage 2/3 (8 scenarios)"))
nes += [
 T("nes_warmreset_def", "nes", "quick", ["x"], "python3 warmreset3.py x.nes", 12, 600, "t", [P(r"^PASS")], desc="options survive a warm reset"),
 T("nes_warmreset_all", "nes", "full", ["x", "xcolours", "xfps", "xfpsextrap", "xfpscolours", "xfpsextrapcolours"],
   "python3 warmreset3.py x.nes xcolours.nes xfps.nes xfpsextrap.nes xfpscolours.nes xfpsextrapcolours.nes", 30, 900, "t", [P(r"^PASS", 6)], desc="warm reset on all six builds"),
 T("nes_ending_def", "nes", "quick", ["x"], "python3 endg.py x.nes 13 4000 en_x 1", 15, 600, "t", [P(r"\(1776, 0, 2,")], desc="ending reached at frame 1776 (4000-frame scripted run)"),
 T("nes_ending_fc", "nes", "full", ["xfpscolours"], "python3 endg.py xfpscolours.nes 13 4000 en_fc 1", 15, 600, "t", [P(r"\(1776, 0, 2,")], desc="same, --fps --colours"),
]
K_RVQS = [{"line": r"^FAIL (KNIGHT|LEGEND) D\+B: stays crouched through throw", "whole": r"CHECKS \d+ FAILS 2\b", "note": "KNOWN F5: duck-flag flicker (rv_qs, default and --colours builds); exactly 2 fails allowed"}]
nes += [
 T("nes_rvqs_def", "nes", "quick", ["x", "clean"], "python3 rv_qs.py x.nes clean.nes", 110, 1200, "t", [P(r"CHECKS \d+ FAILS 0\b")], known=K_RVQS, desc="QUICKSTAND vs clean ROM (105 checks)"),
 T("nes_rvqs_fc", "nes", "full", ["xfpscolours", "clean"], "python3 rv_qs.py xfpscolours.nes clean.nes", 110, 1200, "t", [P(r"CHECKS \d+ FAILS 0\b")], desc="same, --fps --colours (105/105 expected)"),
 T("nes_rvqs_colours", "nes", "full", ["xcolours", "clean"], "python3 rv_qs.py xcolours.nes clean.nes", 110, 1200, "t", [P(r"CHECKS \d+ FAILS 0\b")], known=K_RVQS, desc="same, --colours build (F5 also expected here)"),
 T("nes_qsladder_def", "nes", "quick", ["x", "clean"], "python3 qs_ladder.py x.nes clean.nes", 55, 900, "t", [P(r"TOTAL (\d+) / \1\b")], desc="QUICKSTAND on ladders, ORIGINAL trace == clean"),
 T("nes_qsladder_fc", "nes", "full", ["xfpscolours", "clean"], "python3 qs_ladder.py xfpscolours.nes clean.nes", 55, 900, "t", [P(r"TOTAL (\d+) / \1\b")],
   known=[{"line": r"^FAIL (ORIGINAL|ORIG\+QS): .*(identical to clean)", "whole": r"TOTAL 16 / 19\b", "note": "KNOWN: ladder trace differs from clean on FPS builds (pre-existing; exactly 16/19 allowed)"}], desc="same, --fps --colours"),
 T("nes_qshit_def", "nes", "quick", ["x", "clean"], "python3 qs_hit.py x.nes clean.nes", 60, 900, "t", [P(r"TOTAL (\d+) / \1\b")], desc="QUICKSTAND + enemy hits, ORIGINAL trace == clean"),
 T("nes_qshit_fc", "nes", "full", ["xfpscolours", "clean"], "python3 qs_hit.py xfpscolours.nes clean.nes", 60, 900, "t", [P(r"TOTAL (\d+) / \1\b")],
   known=[{"line": r"^FAIL (ORIGINAL|ORIG\+QS): .*(identical to clean)", "whole": r"TOTAL 10 / 12\b", "note": "KNOWN: hit trace differs from clean on FPS builds (pre-existing; exactly 10/12 allowed)"}], desc="same, --fps --colours"),
 T("nes_poweron_fc", "nes", "full", ["xfpscolours"], "python3 t_fps_poweron.py xfpscolours.nes 64 600", 130, 1800, "t", [P(r"picture differs from zero-RAM in 0, bad \$38/\$39 seeds 0 \[\]")], desc="power-on RAM garbage: 64 random seeds, FPS state sane"),
 T("nes_poweron_play_fc", "nes", "full", ["xfpscolours"], "python3 t_fps_poweron.py xfpscolours.nes 64 1200 1", 230, 2400, "t", [P(r"picture differs from zero-RAM in 0, bad \$38/\$39 seeds 0 \[\]")], desc="same, into play, 1200 frames"),
]
SC = "title_demo,sec0_rand,sec0_walk,sec1_rand,sec2_rand,sec3_rand,sec3_walk,sec4_rand,sec5_walk,sec6_rand,sec7_rand,sec8_rand,sec9_walk,sec10_rand,sec11_rand,sec12_rand,sec13_rand,ending_true,ending_trap,twoP,gameover_cont,continue,pause,options,boss2,boss6,boss8"
PARP = [P(r"ramdiff 0 \[\] flowdiff None crash None", 27)]
PARF = [r"ramdiff [1-9]", r"flowdiff (?!None)\S", r"crash (?!None)\S"]
nes += [
 T("nes_parity_on_fc", "nes", "full", ["x", "xfpscolours"], "python3 par.py x.nes xfpscolours.nes %s" % SC, 460, 3600, "t", PARP, fail=PARF, desc="logic-RAM parity default vs --fps --colours, FPS 60 ON (27 scenarios)"),
 T("nes_parity_off_fc", "nes", "full", ["x", "xfpscolours"], "python3 par.py x.nes xfpscolours.nes %s off" % SC, 460, 3600, "t", PARP, fail=PARF, desc="same, FPS 60 OFF (logic RAM only; NOT pixel-exact, see known issues)"),
]
RAFTF = [r"'B', 'STUCK'\)"]
nes += [
 T("nes_raft_knight_def", "nes", "full", ["x", "nf"], "python3 rv_raft.py ../b/nf.nes ../b/x.nes 00 00 knight_def", 360, 1800, "tr", [P(r"TOTAL")], fail=RAFTF, desc="raft respawn fix vs no-fix control (KNIGHT): fixed build never stuck"),
 T("nes_raft_knight_fc", "nes", "full", ["xfpscolours", "nffpscolours"], "python3 rv_raft.py ../b/nffpscolours.nes ../b/xfpscolours.nes 00 00 knight_fc", 360, 1800, "tr", [P(r"TOTAL")], fail=RAFTF, desc="same, --fps --colours"),
 T("nes_raft_kbon_def", "nes", "full", ["x", "nf"], "python3 rv_raft.py ../b/nf.nes ../b/x.nes 80 00 kbon_def", 100, 1200, "tr", [P(r"TOTAL")], env={"RV_FAM": "SA"}, fail=RAFTF + [r"\bDIFF first"], desc="KNOCKBACK ON == original raft behaviour"),
 T("nes_raft_orig_vs_clean_def", "nes", "full", ["x", "clean"], "python3 rv_raft.py ../b/clean.nes ../b/x.nes FF C2 orig_vs_clean_def", 100, 1200, "tr", [P(r"TOTAL")], env={"RV_FAM": "SA"}, fail=RAFTF + [r"\bDIFF first"], desc="ORIGINAL preset == clean ROM on raft hits"),
 T("nes_raft_legend_vs_clean_def", "nes", "full", ["x", "clean"], "python3 rv_raft.py ../b/clean.nes ../b/x.nes D2 81 legend_vs_clean_def", 100, 1200, "tr", [P(r"TOTAL")], env={"RV_FAM": "SA"}, fail=RAFTF + [r"\bDIFF first"], desc="LEGEND preset == clean ROM on raft hits"),
 T("nes_raft_orig_vs_clean_fc", "nes", "full", ["xfpscolours", "clean"], "python3 rv_raft.py ../b/clean.nes ../b/xfpscolours.nes FF C2 orig_vs_clean_fc", 100, 1200, "tr", [P(r"TOTAL")], env={"RV_FAM": "SA"}, fail=RAFTF + [r"\bDIFF first"],
   known=[{"line": r"\bDIFF first", "note": "KNOWN (assumed, see RESUME): FPS-build timing differs from the clean ROM; present in the T3 verification log b_raft_orig_vs_clean_fc.txt"}], desc="ORIGINAL preset vs clean on --fps --colours"),
]
STK = "title_demo,options,pause,gameover_cont,continue,twoP,ending_true,ending_trap,sec0_clear,sec3_clear,sec5_clear,sec7_clear,sec9_clear,sec11_clear,sec12_clear,sec13_clear,boss6,sec2_walk,sec4_walk"
nes += [
 T("nes_stack_def", "nes", "full", ["x"], "python3 rv_stack.py ../b/x.nes 12 " + STK, 1830, 10800, "tc", [P(r"FOREIGN writes to FPS persistent bytes: 0 \[\]")], desc="stack depth + FPS-bytes overwrite watch (default build). boss6 stack margin ~11 bytes is expected (informational)"),
 T("nes_stack_fc", "nes", "full", ["xfpscolours"], "python3 rv_stack.py ../b/xfpscolours.nes 13 " + STK, 1850, 10800, "tc", [P(r"FOREIGN writes to FPS persistent bytes: 0 \[\]")], desc="same, --fps --colours (colbase 13)"),
]

# ---- v0.6.4 JUMP HEIGHT (scripts copied from NES/jump-work/tests into nes/bench/jh; par_al from t)
TAPRE = [P(r"hold\s+3: rise by phase \[14, 14, 14\]", 2), P(r"hold\s+6: rise by phase \[21, 21, 21\]", 2), P(r"hold\s+9: rise by phase \[27, 27, 27\]", 2),
         P(r"hold (12|15|18|21|24|30): rise by phase \[32, 32, 32\]", 12)]
JHHOLD = [P(r"frames pix diff=0 ", 9), P(r"^scenarios 9 ")]
JHHOLDF = [r"frames pix diff=[1-9]", r"RAM diff cells=(1[6-9]|[2-9]\d|\d{3,})\b"]
nes += [
 T("nes_jh_hold_def", "nes", "quick", ["x", "p_x"], "python3 jh_hold.py x.nes p_x.nes", 60, 900, "jh", JHHOLD, fail=JHHOLDF,
   desc="JUMP HEIGHT VARIABLE, A held through the rise == v0.6.3 frame for frame (9 scenarios: stand/walk R/walk L x 3 tick phases; PIXELS must be identical on every frame; RAM may differ by <=15 cells = 1-frame transients/stack residue, observed max 8)"),
 T("nes_jh_hold_fc", "nes", "full", ["xfpscolours", "p_xfpscolours"], "python3 jh_hold.py xfpscolours.nes p_xfpscolours.nes", 120, 1200, "jh", JHHOLD, fail=JHHOLDF, desc="same, --fps --colours vs v0.6.3 --fps --colours"),
 T("nes_jh_tap_var", "nes", "full", ["x"], "python3 jh_tap.py x.nes 0", 150, 1200, "jh", TAPRE, desc="JUMP HEIGHT VARIABLE: A held 3 / 6 / 9 / >=12 frames -> 14 / 21 / 27 / 32 px rise (stand and walk, 3 tick phases)"),
 T("nes_jh_tap_orig_clean", "nes", "full", ["x", "clean"], "python3 jh_tap.py x.nes 8 > o_x.txt; python3 jh_tap.py clean.nes -1 > o_c.txt; cat o_x.txt; cmp o_x.txt o_c.txt && echo 'ORIGINAL JUMP HEIGHT bit: tap arcs identical to the clean ROM (cmp ok)'", 300, 1800, "jh",
   [P(r"tap arcs identical to the clean ROM \(cmp ok\)"), P(r"hold\s+3: rise by phase \[32, 32, 32\]", 2)], desc="JUMP HEIGHT ORIGINAL (AL_MODE bit 3): every tap rises like the clean ROM (rise + air time identical for holds 1-30)"),
 T("nes_jh_opt_def", "nes", "full", ["x", "q_x"], "python3 jh_opt.py ../b/x.nes 11 0 0", 25, 600, "jh", [CHK], desc="JUMP HEIGHT OPTIONS row (52 checks): labels OCR, values, AL_MODE bit 3, presets, independence from AIR LANCE, every row toggles"),
 T("nes_jh_opt_colours", "nes", "full", ["xcolours", "q_xcolours"], "python3 jh_opt.py ../b/xcolours.nes 12 0 12", 25, 600, "jh", [CHK], desc="same, --colours (55 checks)"),
 T("nes_jh_opt_fps", "nes", "full", ["xfps", "q_xfps"], "python3 jh_opt.py ../b/xfps.nes 12 12 0", 25, 600, "jh", [CHK], desc="same, --fps (55 checks)"),
 T("nes_jh_opt_fc", "nes", "full", ["xfpscolours", "q_xfpscolours"], "python3 jh_opt.py ../b/xfpscolours.nes 13 12 13", 30, 600, "jh", [CHK], desc="same, --fps --colours (58 checks; 15 rows, description row 21)"),
 T("nes_jh_surv_def", "nes", "full", ["x"], "python3 jh_surv.py x.nes sec3_rand,sec3_walk,sec8_rand,sec8_walk 00 00 00 && python3 jh_surv.py x.nes sec3_rand,sec3_walk,sec8_rand,sec8_walk FF C0 0F && python3 jh_surv.py x.nes sec3_rand,sec3_walk,sec8_rand,sec8_walk 5A 5A 0F", 150, 1800, "jh", [P(r"^PASS", 12)],
   desc="options bytes ($06D4/$06D5/$071E incl. JUMP HEIGHT bit 3) survive stage 2 towers / stage 3 cave: three option sets x 4 scenarios"),
 T("nes_jh_surv_fc", "nes", "full", ["xfpscolours"], "python3 jh_surv.py xfpscolours.nes sec3_rand,sec3_walk,sec8_rand,sec8_walk 00 00 00 && python3 jh_surv.py xfpscolours.nes sec3_rand,sec3_walk,sec8_rand,sec8_walk FF C0 0F", 150, 1800, "jh", [P(r"^PASS", 8)],
   desc="same, --fps --colours (the 5A sentinel is not run: bit 3 of FK_PRESET is a one-shot ending flag there, identical on v0.6.3)"),
 T("nes_par_al_def", "nes", "full", ["x", "p_x"], "python3 par_al.py p_x.nes x.nes sec1_rand,sec3_rand,sec5_walk,sec8_rand,sec10_rand,gameover_cont,boss2 qson", 240, 2400, "t", [P(r"ramdiff 0 \[\] flowdiff None crash None", 7)], fail=PARF, env={"ALMODE": "08"},
   desc="lockstep logic-RAM parity v0.6.3 vs v0.6.4 with JUMP HEIGHT ORIGINAL (AL_MODE $08, AIR LANCE ALIGN as in v0.6.3): 0 RAM / flow diffs"),
 T("nes_par_al_fc", "nes", "full", ["xfpscolours", "p_xfpscolours"], "python3 par_al.py p_xfpscolours.nes xfpscolours.nes sec3_rand,sec3_walk,sec8_rand,boss2 qson", 200, 2400, "t", [P(r"ramdiff 0 \[\] flowdiff None crash None", 4)], fail=PARF, env={"ALMODE": "08"},
   desc="same, --fps --colours"),
]

# ---------------- GBC
G = "{tools}"
def gt(id, set_, cmd, est, pass_, desc, known=None, timeout=300, fail=None):
    return T(id, "gbc", set_, ["rom"] + (["clean"] if "{clean}" in cmd else []), cmd, est, timeout, None, pass_, desc=desc, known=known, fail=fail)
gbc = [
 gt("gbc_jump", "quick", "python3 {tools}/t_jump.py {clean} {rom}", 25, [P(r"^RESULT PASS")], "JUMP HEIGHT: VARIABLE == clean on full hold, ORIGINAL == clean, taps shorter"),
 gt("gbc_menu12", "quick", "python3 {tools}/t_menu12.py {rom}", 2, [P(r"^RESULT PASS")], "13-row options page: every row toggles, presets, EXIT, no flicker"),
 gt("gbc_spk12", "quick", "python3 {tools}/t_spk12.py {clean} {rom}", 15, [P(r"^RESULT PASS")], "SPARKLES ON/OFF, options persistence, found-list reset"),
 gt("gbc_hit", "quick", "python3 {tools}/t_hit.py {rom}", 3, [P(r"hit@364 screenX 0x50->0x50 \(hop 80f\) mercy flag 362f")], "stage-1 idle hit: knockback distance + mercy length (golden, v0.12)"),
 gt("gbc_air", "quick", "python3 {tools}/t_air.py {rom}", 3, [P(r"standing\+Right: dx \+8px  peak 0px  air 14f"), P(r"run right, Left mid: dx -10px  peak 21px  air 14f"), P(r"run right, no input: dx \+14px  peak 21px  air 14f")], "AIR CONTROL travel/peak/airtime (golden, v0.12)"),
 gt("gbc_qs", "quick", "python3 {tools}/t_qs.py {rom} --clean", 5, [P(r"walking after 3 frames"), P(r"QS off: .*walking after 176 frames"), P(r"clean ROM: state 2; walking after None")], "QUICK STAND on/off vs clean (3 / 176 frames)"),
 gt("gbc_ladder", "quick", "python3 {tools}/t_ladder.py {rom}", 3, [P(r"climb 81f, top at y 7, mercy after step-off 42 frames")], "ladder safety: 42 mercy frames after step-off"),
 gt("gbc_continue", "quick", "python3 {tools}/t_continue.py {rom}", 5, [P(r"title cursor row 3"), P(r"after START: lives 3 stage index 1")], "game over -> CONTINUE preselected, continues stage 2"),
 gt("gbc_endgame_cross", "quick", "python3 {tools}/t_endgame.py {rom} 00 0", 3, [P(r"\$C0C2 = 0 ")], "endgame aid: cross kill proceeds to the final stage"),
 gt("gbc_endgame2_cross", "quick", "python3 {tools}/t_endgame2.py {rom} 00 4", 3, [P(r"\(338, 0, False\)")], "endgame: held cross kills the boss, $C0C2 = 0"),
 gt("gbc_endgame2_torch", "quick", "python3 {tools}/t_endgame2.py {rom} 00 2", 3, [P(r"\(605, 0, False\)")], "endgame: held torch kills the boss, $C0C2 = 0"),
 gt("gbc_spawn", "quick", "python3 {tools}/t_spawn.py {rom} 00 4000", 5, [P(r" 0 within 32 px \[\]")], "fair spawns: no zombie spawns within 32 px"),
 gt("gbc_wdrop", "quick", "python3 {tools}/t_wdrop.py {rom} 00 1", 3, [P(r"picked at arthur x 110 weapon now 0"), P(r"walk back: weapon 0 arthur x 109")], "weapon drop test (golden, v0.12)"),
 gt("gbc_camrun_s0", "quick", "python3 {tools}/t_camrun.py {rom} 0 0 3000", 5, [P(r"max cam \d+ max step 2\b")], "camera bot run stage 1: max camera step 2"),
 gt("gbc_camrun_s1", "full", "python3 {tools}/t_camrun.py {rom} 1 0 6000", 10, [P(r"max cam \d+ max step 2\b")], "camera bot run stage 2"),
 gt("gbc_camrun_s0_long", "full", "python3 {tools}/t_camrun.py {rom} 0 0 12000", 20, [P(r"max cam \d+ max step 2\b")], "camera bot run stage 1, 12000 frames"),
 gt("gbc_hit_orig", "full", "python3 {tools}/t_hit.py {rom} FF", 3, [P(r"hit@\d+ screenX")], "hit with ORIGINAL settings (FK_SET FF) runs (smoke)"),
 gt("gbc_air_orig", "full", "python3 {tools}/t_air.py {rom} FF", 3, [P(r"standing\+Right")], "air control with ORIGINAL settings (smoke)"),
 gt("gbc_ladder_orig", "full", "python3 {tools}/t_ladder.py {rom} FF", 3, [P(r"climb \d+f")], "ladder with ORIGINAL settings (smoke)"),
 gt("gbc_spawn_orig", "full", "python3 {tools}/t_spawn.py {rom} FF 4000", 5, [P(r"zombies, \d+ within 32 px")], "spawns with ORIGINAL settings (smoke)"),
 gt("gbc_wdrop_w2", "full", "python3 {tools}/t_wdrop.py {rom} 00 2", 3, [P(r"walk back: weapon")], "weapon drop with weapon 2 (smoke)"),
 gt("gbc_wdrop_orig", "full", "python3 {tools}/t_wdrop.py {rom} FF 1", 3, [P(r"walk back: weapon")], "weapon drop ORIGINAL (smoke)"),
]

# ---------------- Genesis
def gg(id, set_, cmd, est, pass_, desc, **kw):
    return T(id, "genesis", set_, ["rom"] + (["clean"] if "{clean}" in cmd else []), cmd, est, 900, None, pass_, desc=desc, **kw)
gen = [
 gg("gen_core", "quick", "python3 {tools}/t_core.py {rom}", 26, [P(r"ORIGINAL vs clean, (idle 600|bot 3000|tapbot 3000) frames: 0 frames differ", 3)], "ORIGINAL == clean ROM RAM every frame (idle/bot/tapbot) + knockback/mercy table"),
 gg("gen_menu6", "quick", "python3 {tools}/t_menu6.py {rom} {out}/gen_menu6.png", 3, [P(r"^RESULT: PASS")], "v0.7 options page (9 rows): every row toggles the right bit, presets, reset, wrap, EXIT, overscan"),
 gg("gen_air", "quick", "python3 {tools}/t_air.py {rom} {out}/gen_air.png", 4, [P(r"clean: .* \| OFF: .* \| FULL:", 4)], "AIR CONTROL: the OFF column must equal the clean column (checked via 'pairs')"),
 gg("gen_ladder", "quick", "python3 {tools}/t_ladder.py {rom}", 3, [P(r"LADDER ON: invincible"), P(r"LADDER OFF: invincible")], "ladder safety ON/OFF both run (numbers in the log)"),
 gg("gen_cont", "quick", "python3 {tools}/t_cont.py {rom} 3", 15, [P(r"done after \d+ frames; 3 continue screens")], "three CONTINUE screens"),
 gg("gen_jump", "quick", "python3 {tools}/t_jump.py {rom} {out}/gen_jump_evidence.txt", 8, [P(r"^RESULT: PASS")], "JUMP HEIGHT: ORIGINAL == clean, VARIABLE full hold == clean, taps shorter"),
 gg("gen_wdrop2", "quick", "python3 {tools}/t_wdrop2.py {rom} FF {out}/gen_wdrop2.png", 3, [P(r"final item x \d+ arthur x \d+")], "weapon pickup with ORIGINAL settings runs"),
 gg("gen_parity_wd", "quick", "python3 {tools}/t_parity_wd.py {rom} {clean}", 3, [P(r"0 frames differ")], "ORIGINAL == clean across the weapon pickup"),
 gg("gen_armor", "quick", "python3 {tools}/t_armor.py {rom} {out}/gen_armor", 60, [P(r"^RESULT: PASS")], "BETTER ARMOR: gold -> steel -> boxers -> death with it on, gold -> boxers with it off, ORIGINAL == clean in gold, charge state, duck, regained gold, weapon pickup"),
 gg("gen_store", "quick", "python3 {tools}/t_store.py {rom}", 27, [P(r"^RESULT: PASS")], "options-storage canary: FK block $FF5A00-0F never overwritten in stages 0,1,2,3,5 + CONTINUE loop"),
 gg("gen_store_long", "full", "python3 {tools}/t_store.py {rom} 12000", 110, [P(r"^RESULT: PASS")], "same canary, 12000 frames per stage"),
 gg("gen_trace_velocity", "full", "python3 {tools}/t_trace_velocity.py {rom} 3000", 60, [P(r"pc~[0-9A-F]+ \+\$1[46]")], "machine68k write trace of Arthur X/Y velocity (smoke: runs and traces; needs machine68k)", needs_py=["machine68k"]),
]
gen[2]["pairs"] = r"clean: (.*?) \| OFF: (.*?) \|"

doc = {
 "schema": 1,
 "note": "Expected values and test inventory for regression/run_all.sh. ROM paths are relative to the project root. Regexes are Python re, matched per line unless 'whole'.",
 "verdict_rules": {"default_fail": [R, r"(?m)^Traceback \(most recent call last\)"], "statuses": "PASS FAIL KNOWN SKIP (TIMEOUT counts as FAIL)"},
 "platforms": {
  "nes": {
    "title": "NES (v0.6.4, build.py + cc65, cynes/py65 headless)", "version": "0.6.4",
    "clean": {"md5": "80dcd911aaa221fd3de883d5128eb97c", "candidates": ["regression/clean/nes_clean.nes", "NES/tools/gng.nes", "NES/quickstand-work/tests-v063/w/b/clean.nes"]},
    "builder": {"kind": "nes", "src": "NES/src", "overlay_nofix": "regression/nes/src-nf-overlay", "needs": ["ca65", "ld65"]},
    "default_build": "x", "playtest_build": "xfpscolours", "builds": nesb,
    "tests": nes,
    "known_issues": [
      "FPS 60 OFF is not pixel-exact vs the original (3.0%/2.0% of frames differ); logic RAM identical. nes_parity_off_fc compares logic RAM only.",
      "Ladder/hit trace diffs vs the clean ROM on FPS builds are pre-existing: nes_qsladder_fc (16/19) and nes_qshit_fc (10/12) report KNOWN.",
      "rv_qs F5 duck-flag flicker (D+B stays crouched through throw, KNIGHT and LEGEND) on default and --colours builds: nes_rvqs_def / nes_rvqs_colours report KNOWN with exactly 2 fails; 105/105 expected on --fps --colours.",
      "boss6 stack margin is about 11 bytes (nes_stack_*): informational, the test passes while no FPS persistent byte is overwritten.",
      "--colours stack margins are 3 bytes in blocks $0100/$0120 (technical doc 12); use rv_stack.py only, never t_col_stack.py / t_fps_stackwatch.py (spurious NMI injection).",
      "Tests are headless cynes + py65 only: not Mesen/Nestopia/FCEUX/hardware.",
      "Not included (measure-only, no verdict): spr_ovf sprite-list overwrite measurement, AIR LANCE meas/scen vs v0.6.2, jh_fps (OAM Y print, no verdict). par_al IS included since v0.6.4 as nes_par_al_* (v0.6.3 baseline p_* vs v0.6.4 with JUMP HEIGHT ORIGINAL, AL_MODE $08).",
      "v0.6.4: the OCR/glyph reference ROMs q_* (v0.6.2) and the v0.6.3 baselines p_* are aux builds: delivered ROMs only, never built from the current source. Tests that navigate with blind A taps (qs_ladder) poke AL_MODE=$08 (JUMP HEIGHT ORIGINAL) so the taps jump as in v0.6.3."]
  },
  "gbc": {
    "title": "GBC (v0.12, build.py, pyboy headless)", "version": "0.12",
    "clean": {"md5": "9b846e9a4eb6b80cdbc8e6c82f2b9e9e", "candidates": ["GBC/tools/gng.gbc"]},
    "builder": {"kind": "gbc", "cwd": "GBC", "cmd": "python3 tools/build.py tools/gng.gbc {out}", "needs": []},
    "tools": "GBC/tools", "default_build": "rom",
    "builds": {"rom": {"ext": "gbc", "md5": "04926db396ce58c7991b0cc18473e749", "prebuilt": ["GBC/builds/Fair Knight GBC v0.12 - jump height and sparkles only/Ghosts'n Goblins (GBC) [Fair Knight v0.12].gbc"]}},
    "tests": gbc,
    "known_issues": [
      "Row label is 'JUMP HT' (11-char label does not fit).",
      "t_orig (ORIGINAL vs clean over 4000 frames) is NOT in the suite: it diverges at frames ~1497/1368 unless the RNG timer read is neutralised (known caveat). Run tools/t_orig.py by hand if needed.",
      "Bot tests (t_camrun, t_spkcam) use short A taps; with JUMP HEIGHT VARIABLE they can get stuck on obstacles (use SET2 bit 0 for such bots). The suite's camrun tests pass SET2=0 and were green on v0.12.",
      "Other GBC tools (t_dip, t_rise, t_run, t_cam*, t_secrets, t_stage...) are measurement/helper scripts, not regression tests."]
  },
  "genesis": {
    "title": "Genesis (v0.7, build.py + m68k binutils, libretro Genesis Plus GX master core)", "version": "0.7",
    "clean": {"md5": "c61ff4bcdf10813c74f36ab57e29f646", "candidates": ["Genesis/tools/gng.md"]},
    "builder": {"kind": "genesis", "cwd": "Genesis", "cmd": "python3 src/build.py tools/gng.md {out}", "needs": ["m68k-linux-gnu-as", "m68k-linux-gnu-ld", "m68k-linux-gnu-objcopy", "m68k-linux-gnu-nm"]},
    "tools": "Genesis/tools", "default_build": "rom",
    "core": {"env": "FK_GPGX", "vendored": "regression/vendor/genesis_plus_gx_libretro.so", "source": "libretro/Genesis-Plus-GX master 51348f6 (2026-11-25), built with make -f Makefile.libretro"},
    "builds": {"rom": {"ext": "md", "md5": "9c4a5badfb518c004daf63cdbb766c12", "prebuilt": ["Genesis/builds/Fair Knight Genesis v0.7 - armor step-down/Ghouls 'n Ghosts (USA, Europe) [Fair Knight Genesis v0.7].md"], "newest_glob": "Genesis/builds/*/*.md", "note": "Fallback when the pinned delivered ROM is missing: newest .md under Genesis/builds (MD5 then only reported). When a newer Genesis version is built, update md5/prebuilt here (and tools/gen_expected.py)."}},
    "tests": gen,
    "known_issues": [
      "The Ubuntu libretro-genesisplusgx package (1.7.4/1.7.5) CANNOT run the saved states (st_*.bin are 1.7.6 format); the vendored master build is required.",
      
      "t_wdrop.py (state generator, bot never reaches a pickup at FKSET 00) and t_wdrop2.py with FKSET 00 (IndexError) are not used; gen_wdrop2 runs with FF.",
      "gen_trace_velocity needs machine68k (pip; no cp310 wheel exists, needs a compiler there; the suite SKIPs that one test when it is missing; cp312 wheel vendored). 2026-12-22 fix: fkreg.py now puts the venv python first on PATH, so the tests' 'python3' is the venv python (before, the test ran with /usr/bin/python3 and died with ModuleNotFoundError: machine68k). gtrace/gtrace2/cmp2/run1 are analysis helpers, not tests.", "Old Genesis t_menu.py was archived to Genesis/tools/archived by the v0.6 session; the suite uses t_menu6.py."]
  }
 },
 "not_included": {"snes": "SNES/tools tests need a libretro snes9x core (hard-coded /usr/lib/x86_64-linux-gnu/libretro/snes9x_libretro.so) that is not on this PC's tree and not vendored; SNES has no RESUME.md/AGENTS.md describing a test run. Add a platform block to expected.json once a core is vendored."}
}
json.dump(doc, open(OUT, "w"), indent=1)
print("tests:", len(nes), len(gbc), len(gen))
