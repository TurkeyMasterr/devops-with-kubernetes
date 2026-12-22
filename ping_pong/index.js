const http = require('http')

const port = process.env.PORT || 3000
let counter = 0   // in memory only: resets when the pod restarts

// GET /pingpong returns "pong N" and then adds 1 to the counter
const server = http.createServer((req, res) => {
  if (req.method === 'GET' && req.url === '/pingpong') {
    res.writeHead(200, { 'Content-Type': 'text/plain' })
    res.end(`pong ${counter}\n`)
    counter++
  } else {
    res.writeHead(404, { 'Content-Type': 'text/plain' })
    res.end('Not found\n')
  }
})

server.listen(port, () => console.log(`Server started in port ${port}`))

process.on('SIGTERM', () => process.exit(0))

