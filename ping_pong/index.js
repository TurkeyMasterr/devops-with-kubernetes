// App: ping-pong (exercise 3.4)
// Save as: ping_pong/index.js
const http = require('http')
const { Pool } = require('pg')

const port = process.env.PORT || 3000

// The pg library reads these four variables by itself, so they never appear in the code below
const required = ['PGHOST', 'PGUSER', 'PGPASSWORD', 'PGDATABASE']
const missing = required.filter((name) => !process.env[name])
if (missing.length > 0) {
  console.error(`Missing environment variables: ${missing.join(', ')}`)
  process.exit(1)
}

const pool = new Pool({ connectionTimeoutMillis: 3000 })

// Without this, a database restart would crash the app
pool.on('error', (err) => console.error(`Lost a database connection: ${err.message}`))

// Creates the table with one row, the counter. Does nothing if they already exist
const prepareDatabase = async () => {
  await pool.query('CREATE TABLE IF NOT EXISTS pingpong (id INTEGER PRIMARY KEY, count INTEGER NOT NULL)')
  await pool.query('INSERT INTO pingpong (id, count) VALUES (1, 0) ON CONFLICT (id) DO NOTHING')
}

// Adds 1 in the database and returns the count from before
const addPing = async () => {
  const result = await pool.query('UPDATE pingpong SET count = count + 1 WHERE id = 1 RETURNING count - 1 AS previous')
  return result.rows[0].previous
}

const getCount = async () => {
  const result = await pool.query('SELECT count FROM pingpong WHERE id = 1')
  return result.rows[0].count
}

// GET / returns "pong N", then adds 1 (for people; the HTTPRoute turns /pingpong into /)
// GET /healthz returns "ok" (for the load balancer's health check; does not touch the count)
// GET /pings returns only the count (for the log output app, inside the cluster)
const server = http.createServer(async (req, res) => {
  const reply = (status, text) => {
    res.writeHead(status, { 'Content-Type': 'text/plain' })
    res.end(text)
  }

  try {
    if (req.method === 'GET' && req.url === '/healthz') {
      reply(200, 'ok\n')
    } else if (req.method === 'GET' && req.url === '/') {
      reply(200, `pong ${await addPing()}\n`)
    } else if (req.method === 'GET' && req.url === '/pings') {
      reply(200, String(await getCount()))
    } else {
      reply(404, 'Not found\n')
    }
  } catch (err) {
    console.error(`Database error: ${err.message || err.code}`)
    reply(500, 'Database error, see the logs\n')
  }
})

// Tries the database every 3 seconds, and only starts the server once it answers
const start = async () => {
  while (true) {
    try {
      await prepareDatabase()
      break
    } catch (err) {
      console.error(`Database at ${process.env.PGHOST} not ready: ${err.message || err.code}`)
      await new Promise((resolve) => setTimeout(resolve, 3000))
    }
  }
  console.log(`Connected to the database at ${process.env.PGHOST}`)
  server.listen(port, () => console.log(`Server started in port ${port}`))
}

start()

process.on('SIGTERM', () => process.exit(0))

