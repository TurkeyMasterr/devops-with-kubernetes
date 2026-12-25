const fs = require('fs')
const http = require('http')

const logFile = process.env.LOG_FILE || '/shared/log.txt'   // written by the writer container
const pingpongUrl = process.env.PINGPONG_URL                // where to ask for the ping-pong count
const port = process.env.PORT || 3000

if (!pingpongUrl) {
  console.error('PINGPONG_URL is not set')
  process.exit(1)
}

// Asks the ping-pong app for its count over HTTP
const getCount = async () => {
  const response = await fetch(pingpongUrl, { signal: AbortSignal.timeout(3000) })
  if (!response.ok) throw new Error(`HTTP status ${response.status}`)
  return (await response.text()).trim()
}

// GET /status returns the newest log line and the number of ping-pong requests
const server = http.createServer(async (req, res) => {
  if (req.method !== 'GET' || req.url !== '/status') {
    res.writeHead(404, { 'Content-Type': 'text/plain' })
    return res.end('Not found\n')
  }

  let lastLine
  try {
    lastLine = fs.readFileSync(logFile, 'utf8').trim().split('\n').pop()
  } catch (err) {
    console.error(err.message)
    res.writeHead(500, { 'Content-Type': 'text/plain' })
    return res.end(`Cannot read ${logFile}\n`)
  }

  try {
    const count = await getCount()
    res.writeHead(200, { 'Content-Type': 'text/plain' })
    res.end(`${lastLine}.\nPing / Pongs: ${count}\n`)
  } catch (err) {
    // err.cause holds the network reason, such as ENOTFOUND or ECONNREFUSED
    const reason = err.cause?.code || err.message
    console.error(`Cannot reach ${pingpongUrl}: ${reason}`)
    res.writeHead(502, { 'Content-Type': 'text/plain' })
    res.end(`Cannot reach ${pingpongUrl}: ${reason}\n`)
  }
})

server.listen(port, () => console.log(`Server started in port ${port}, asking ${pingpongUrl} for the count`))

process.on('SIGTERM', () => process.exit(0))

