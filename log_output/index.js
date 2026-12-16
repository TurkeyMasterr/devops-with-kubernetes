const crypto = require('crypto')

const id = crypto.randomUUID()   // generated once, kept in memory

const print = () => console.log(`${new Date().toISOString()}: ${id}`)

print()
setInterval(print, 5000)

// Node as PID 1 ignores SIGTERM, so without this every pod delete hangs ~30 s
process.on('SIGTERM', () => process.exit(0))
