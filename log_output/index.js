const crypto = require('crypto')
const http = require('http')

const id = crypto.randomUUID()   // generated once, kept in memory
const port = process.env.PORT || 3000

const status = () => `${new Date().toISOString()}: ${id}`

const print = () => console.log(status())
print()
setInterval(print, 5000)

// GET /status returns the current timestamp and the random string
const server = http.createServer((req, res) => {
  if (req.method === 'GET' && req.url === '/status') {
    res.writeHead(200, { 'Content-Type': 'text/plain' })
    res.end(status() + '\n')
  } else {
    res.writeHead(404, { 'Content-Type': 'text/plain' })
    res.end('Not found\n')
  }
})

server.listen(port, () => console.log(`Server started in port ${port}`))

// Node as PID 1 ignores SIGTERM, so without this every pod delete hangs ~30 s
process.on('SIGTERM', () => process.exit(0))

