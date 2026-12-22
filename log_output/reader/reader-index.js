const fs = require('fs')
const http = require('http')
 
const file = process.env.LOG_FILE || '/shared/log.txt'
const port = process.env.PORT || 3000
 
// GET /status returns whatever is in the file right now
const server = http.createServer((req, res) => {
  if (req.method !== 'GET' || req.url !== '/status') {
    res.writeHead(404, { 'Content-Type': 'text/plain' })
    return res.end('Not found\n')
  }
  fs.readFile(file, 'utf8', (err, content) => {
    if (err) {
      console.error(err.message)
      res.writeHead(500, { 'Content-Type': 'text/plain' })
      return res.end(`Cannot read ${file}\n`)
    }
    res.writeHead(200, { 'Content-Type': 'text/plain' })
    res.end(content)
  })
})
 
server.listen(port, () => console.log(`Server started in port ${port}`))
 
process.on('SIGTERM', () => process.exit(0)) 

