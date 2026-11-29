// Kiểm biểu đồ quạt minh họa: đường trung vị phải cạn trong đúng ngày app báo (spec.dryDay), nếu không thì đổi seed/mức chi.
import {SCENES} from '../src/demo/scenes.ts';
import {simulate} from '../src/demo/fanSim.ts';
let bad = 0;
for (const s of SCENES) {
  if (s.kind !== 'app' || !s.fan) continue;
  const {cross, p50} = simulate(s.fan);
  const ok = cross >= s.fan.dryDay && cross < s.fan.dryDay + 1;
  console.log(`scene ${s.id}: median crosses 0 at day ${cross.toFixed(2)} (want ${s.fan.dryDay}..${s.fan.dryDay + 1}), median at payday ${Math.round(p50.at(-1))} ₫ -> ${ok ? 'OK' : 'FAIL'}`);
  if (!ok) bad++;
}
process.exit(bad ? 1 : 0);
