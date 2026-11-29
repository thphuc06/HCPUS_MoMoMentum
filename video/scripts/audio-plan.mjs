// Ghi out/audio-plan.json: kế hoạch dựng (frame), giây đầu từng cảnh và mốc SFX; scripts/mix.py đọc tệp này.
import fs from 'node:fs';
import {SCENES} from '../src/demo/scenes.ts';
import {buildPlan} from '../src/demo/timeline.ts';
import {buildCues, sceneStarts} from '../src/demo/cues.ts';
const manifest = JSON.parse(fs.readFileSync('public/voice/manifest.json', 'utf8'));
const plan = buildPlan(SCENES, manifest, src => fs.existsSync(`public/${src}`));
const ids = SCENES.map(s => s.id);
fs.writeFileSync('out/audio-plan.json', JSON.stringify({...plan, ids, starts: sceneStarts(plan), cues: buildCues(SCENES, plan)}, null, 1));
console.log(`plan ${plan.total} frames, ${buildCues(SCENES, plan).length} cues`);
