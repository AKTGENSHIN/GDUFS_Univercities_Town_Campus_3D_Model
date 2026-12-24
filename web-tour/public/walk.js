// V1.0 uses metres in Blender XY. Z here is a foot height, not an eye height.
const RATE = 4, BLOCKED = 255, STEP = 0.36;

export function createWalk(arrayBuffer) {
  const data = new DataView(arrayBuffer);
  if (data.getUint32(0) !== 0x574c4b31) throw new Error('步行地图格式错误');
  let offset = 4;
  function readLayer() {
    const x0 = data.getInt16(offset, true) * RATE;
    const y0 = data.getInt16(offset + 2, true) * RATE;
    const w = data.getUint16(offset + 4, true);
    const h = data.getUint16(offset + 6, true);
    const runs = data.getUint32(offset + 8, true);
    offset += 12;
    if (w * h > 26_000_000 || offset + 3 * runs > data.byteLength)
      throw new Error('步行地图不完整');
    const cells = new Uint8Array(w * h);
    let end = 0;
    for (let i = 0; i < runs; i++, offset += 3) {
      const next = end + data.getUint16(offset + 1, true);
      cells.fill(data.getUint8(offset), end, next);
      end = next;
    }
    if (end !== cells.length) throw new Error('步行地图尺寸错误');
    function read(u, v) {
      u -= x0; v -= y0;
      if (u < 0 || v < 0 || u >= w || v >= h) return null;
      const c = cells[v * w + u];
      return c === BLOCKED ? null : (c - 96) / 20;
    }
    return {read, x0, y0, w, h};
  }
  const surface = readLayer(), tunnel = readLayer();

  function ground(u, v, z) {
    // Retain the current level while walking under the street.
    if (z < -2.8) {
      const low = tunnel.read(u, v);
      if (low !== null && Math.abs(z - low) < 0.6) return low;
    }
    return surface.read(u, v);
  }

  function height(x, y, z = 0) {
    const u = x * RATE, v = y * RATE;
    const i = Math.round(u), j = Math.round(v);
    const floor = ground(i, j, z);
    if (floor === null) return null;
    // Blend only adjacent treads, never interpolate across a wall or drop.
    const a = u < i ? -1 : 1, b = v < j ? -1 : 1;
    const s = Math.abs(u - i), t = Math.abs(v - j);
    function sample(p, q) {
      const h = ground(p, q, floor);
      return h !== null && Math.abs(h - floor) <= STEP ? h : floor;
    }
    return (floor * (1-s) + sample(i+a, j) * s) * (1-t)
         + (sample(i, j+b) * (1-s) + sample(i+a, j+b) * s) * t;
  }

  function nearest(x, y, z = 0) {
    if (height(x, y, z) !== null) return [x, y];
    const {x0, y0, w, h} = surface;
    const u = x * RATE, v = y * RATE;
    const i = Math.max(x0, Math.min(x0+w-1, Math.round(u)));
    const j = Math.max(y0, Math.min(y0+h-1, Math.round(v)));
    let best = Infinity, result;
    function consider(a, b) {
      const d = (a-u)**2 + (b-v)**2;
      if (d < best && ground(a, b, z) !== null) {
        best = d;
        result = [a / RATE, b / RATE];
      }
    }
    for (let r = 0; r <= Math.max(w, h); r++) {
      for (let d = -r; d <= r; d++) {
        consider(i+d, j-r);
        consider(i+d, j+r);
        if (Math.abs(d) !== r) {
          consider(i-r, j+d);
          consider(i+r, j+d);
        }
      }
      if (best < (r + .5)**2) return result;
    }
    if (!result) throw new Error('地图中没有可用落脚点');
    return result;
  }

  function move(x, y, dx, dy, z = 0) {
    let floor = ground(Math.round(x * RATE), Math.round(y * RATE), z);
    if (floor === null) return nearest(x, y, z);
    // Substeps keep large frame deltas from jumping fences or shoreline.
    const steps = Math.max(1, Math.ceil(Math.hypot(dx, dy) * RATE * 2));
    dx /= steps; dy /= steps;
    function tryStep(a, b) {
      const next = ground(Math.round((x+a)*RATE), Math.round((y+b)*RATE), floor);
      if (next === null || Math.abs(next-floor) > STEP) return false;
      x += a; y += b; floor = next;
      return true;
    }
    for (let i = 0; i < steps; i++) {
      // A successful axis survives even if the perpendicular one is blocked.
      if (Math.abs(dx) >= Math.abs(dy)) {
        tryStep(dx, 0);
        tryStep(0, dy);
      } else {
        tryStep(0, dy);
        tryStep(dx, 0);
      }
    }
    return [x, y];
  }
  return {height, nearest, move};
}
