# Adds `--dump N FILE` to the arcade recomp's gng_headless (ports/headless/main.c), for the palette study only
# (local, never committed to the fork). Every N frames it writes: u32 frame, palette RAM 3800-38FF (RRRRGGGG),
# 3900-39FF (BBBBxxxx), the 256x224 pen-index picture (gng_video_render_indexed), work RAM 0000-1DFF.
# Read with t_pal_arcdump.py. Usage: python3 t_pal_headless_patch.py REPO_DIR, then rebuild gng_headless.
import sys
p=sys.argv[1]+'/ports/headless/main.c'; s=open(p).read()
if '--dump' in s: sys.exit('already patched')
s=s.replace('''	if ((int64_t)frame == ppm_frame)
	{''','''	if (dump_out && dump_every && frame % dump_every == 0)
	{
		static uint8_t idx[GNG_SCREEN_WIDTH * GNG_SCREEN_HEIGHT];
		uint32_t f32 = (uint32_t)frame;
		gng_video_render_indexed(idx);
		fwrite(&f32, 4, 1, dump_out);
		fwrite(gng.palette_ext, 1, 256, dump_out);
		fwrite(gng.palette_base, 1, 256, dump_out);
		fwrite(idx, 1, sizeof(idx), dump_out);
		fwrite(gng.ram, 1, sizeof(gng.ram), dump_out);
	}
	if ((int64_t)frame == ppm_frame)
	{''',1)
s=s.replace('static const char *ppm_path;','static const char *ppm_path;\nstatic FILE *dump_out; static int dump_every;',1)
s=s.replace('''		else if (!strcmp(a, "--ppm"))''','''		else if (!strcmp(a, "--dump")) { dump_every = atoi(NEXT()); dump_out = fopen(NEXT(), "wb"); }
		else if (!strcmp(a, "--ppm"))''',1)
open(p,'w').write(s); print('patched',p)
