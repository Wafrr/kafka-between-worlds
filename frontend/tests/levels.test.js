import test from 'node:test'
import assert from 'node:assert'
import { LEVELS, EXIT, T, canMove } from '../src/levels.js'

test('walls block movement', () => {
  assert.equal(canMove(LEVELS[0].map, 0, 0), false)
  assert.equal(canMove(LEVELS[0].map, 64, 64), true)
})

for (const l of LEVELS) test(`${l.name}: pages and exit are reachable`, () => {
  const seen = new Set(['2,2']), queue = [[2, 2]]
  for (const [c, r] of queue) for (const [x, y] of [[c+1,r],[c-1,r],[c,r+1],[c,r-1]]) {
    if (!seen.has(`${x},${y}`) && canMove(l.map, x * T + 16, y * T + 16)) { seen.add(`${x},${y}`); queue.push([x, y]) }
  }
  for (const p of [...l.pages, EXIT]) assert.ok(seen.has(String(p)), String(p))
})
