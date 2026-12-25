const http = require('http')

const port = process.env.PORT || 3000

// Kept in memory only, so a new pod starts again from 0
let counter = 0

// GET /pingpong returns "pong N", then adds 1 (for people, through the Ingress)
// GET /pings returns only the count (for the log output app, inside the cluster)
const server = http.createServer((req, res) => {
  if (req.method === 'GET' && req.url === '/pingpong') {
    res.writeHead(200, { 'Content-Type': 'text/plain' })
    res.end(`pong ${counter}\n`)
    counter++
  } else if (req.method === 'GET' && req.url === '/pings') {
    res.writeHead(200, { 'Content-Type': 'text/plain' })
    res.end(String(counter))
  } else {
    res.writeHead(404, { 'Content-Type': 'text/plain' })
    res.end('Not found\n')
  }
})

server.listen(port, () => console.log(`Server started in port ${port}`))

process.on('SIGTERM', () => process.exit(0))

