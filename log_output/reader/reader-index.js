const fs = require('fs')
const http = require('http')

const logFile = process.env.LOG_FILE || '/shared/log.txt'   // written by the writer container
const infoFile = process.env.INFO_FILE || '/config/information.txt'   // comes from the ConfigMap, as a file
const message = process.env.MESSAGE                         // comes from the ConfigMap, as an env variable
const pingpongUrl = process.env.PINGPONG_URL                // where to ask for the ping-pong count
const port = process.env.PORT || 3000

if (!pingpongUrl) {
  console.error('PINGPONG_URL is not set')
  process.exit(1)
}

if (!message) {
  console.error('MESSAGE is not set')
  process.exit(1)
}

// Asks the ping-pong app for its count over HTTP
const getCount = async () => {
  const response = await fetch(pingpongUrl, { signal: AbortSignal.timeout(3000) })
  if (!response.ok) throw new Error(`HTTP status ${response.status}`)
  return (await response.text()).trim()
}

// GET / returns "ok" (for the cloud load balancer's health check)
// GET /status returns the file content, MESSAGE, the newest log line and the number of ping-pong requests
const server = http.createServer(async (req, res) => {
  if (req.method === 'GET' && req.url === '/') {
    res.writeHead(200, { 'Content-Type': 'text/plain' })
    return res.end('ok\n')
  }

  if (req.method !== 'GET' || req.url !== '/status') {
    res.writeHead(404, { 'Content-Type': 'text/plain' })
    return res.end('Not found\n')
  }

  // Read on every request, so a changed file shows up without a restart
  let info
  try {
    info = fs.readFileSync(infoFile, 'utf8').trim()
  } catch (err) {
    console.error(err.message)
    res.writeHead(500, { 'Content-Type': 'text/plain' })
    return res.end(`Cannot read ${infoFile}\n`)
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
    res.end(`file content: ${info}\nenv variable: MESSAGE=${message}\n${lastLine}.\nPing / Pongs: ${count}\n`)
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

