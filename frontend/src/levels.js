export const T = 32
export const EXIT = [23, 14]
const build = (walls) => Array.from({ length: 16 }, (_, r) =>
  Array.from({ length: 25 }, (_, c) => r % 15 === 0 || c % 24 === 0 ? '#'
    : c === EXIT[0] && r === EXIT[1] ? 'E'
    : walls.some(([x, y, w, h]) => c >= x && c < x + w && r >= y && r < y + h) ? 'B' : '.').join(''))
const level = (name, floor, block, speed, walls, pages) => ({ name, floor, block, speed, pages, map: build(walls) })
export const LEVELS = [
  level('The Forgotten Library', '#343449', '#554052', 1.15, [[3,2,3,1],[17,2,3,1],[3,6,3,1],[12,6,3,1],[15,10,3,1]], [[5,4],[20,4],[10,9]]),
  level('The Silent City', '#2b3340', '#454d63', 1.35, [[4,3,4,3],[12,3,4,3],[4,9,4,3],[12,9,4,3]], [[10,4],[20,8],[2,13]]),
  level('The Endless Forest', '#22352f', '#14513c', 1.55, [[5,1,1,9],[10,6,1,9],[15,1,1,9],[20,6,1,8]], [[3,13],[12,2],[18,12]]),
  level('The Other Shore', '#4a4658', '#27496b', 1.75, [[1,7,9,2],[13,7,11,2],[6,12,8,1]], [[21,2],[3,11],[18,11]])
]
export function canMove(map, x, y, w = 18, h = 24) {
  return [[-1,-1],[1,-1],[-1,1],[1,1]].every(([sx, sy]) => {
    const t = map[Math.floor((y + sy * h / 2) / T)]?.[Math.floor((x + sx * w / 2) / T)]
    return t === '.' || t === 'E'
  })
}
