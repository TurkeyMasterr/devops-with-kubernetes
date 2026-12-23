const fs = require('fs')
const http = require('http')

const logFile = process.env.LOG_FILE || '/shared/log.txt'          // written by the writer container
const countFile = process.env.COUNT_FILE || '/data/pingpong.txt'   // written by the ping-pong pod
const port = process.env.PORT || 3000

// GET /status returns the newest log line and the number of ping-pong requests
const server = http.createServer((req, res) => {
  if (req.method !== 'GET' || req.url !== '/status') {
    res.writeHead(404, { 'Content-Type': 'text/plain' })
    return res.end('Not found\n')
  }
  try {
    const lastLine = fs.readFileSync(logFile, 'utf8').trim().split('\n').pop()
    const count = fs.readFileSync(countFile, 'utf8').trim()
    res.writeHead(200, { 'Content-Type': 'text/plain' })
    res.end(`${lastLine}.\nPing / Pongs: ${count}\n`)
  } catch (err) {
    console.error(err.message)
    res.writeHead(500, { 'Content-Type': 'text/plain' })
    res.end(`Cannot read ${err.path}\n`)
  }
})

server.listen(port, () => console.log(`Server started in port ${port}`))

process.on('SIGTERM', () => process.exit(0))

