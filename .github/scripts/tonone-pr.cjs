function timestampOnly(rc, status, before, after) {
  if (rc !== '0' || status !== ' M vendor/tonone/.source.json\n') return false
  const stamp = /^  "last_sync": "\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{3}Z",$/gm
  return before !== after &&
    before.match(stamp)?.length === 1 && after.match(stamp)?.length === 1 &&
    before.replace(stamp, '') === after.replace(stamp, '')
}

const file = 'vendor/tonone/.source.json'
const modified = ' M ' + file + '\n'
if (process.argv[2] === '--test') {
  const old = '{\n  "last_sync": "2026-11-12T17:35:59.084Z",\n  "sha": "a"\n}\n'
  const next = old.replace('11-12', '12-14')
  if (!timestampOnly('0', modified, old, next) ||
      timestampOnly('0', modified, old, next.replace('"a"', '"b"')) ||
      timestampOnly('0', modified + ' M vendor/tonone/plugin.json\n', old, next) ||
      timestampOnly('1', modified, old, next)) {
    throw Error('Tonone sync gate regression')
  }
} else {
  const git = (...args) => require('node:child_process')
    .execFileSync('git', args, { encoding: 'latin1' })
  const rc = process.env.SYNC_RC
  const status = git('status', '--porcelain', '--', 'vendor/tonone')
  const skip = rc === '0' && status === modified &&
    !git('diff', '--summary', 'HEAD', '--', file) &&
    timestampOnly(rc, status, git('show', 'HEAD:' + file),
      require('node:fs').readFileSync(file, 'latin1'))
  console.log(skip ? 'skip' : 'review')
}
