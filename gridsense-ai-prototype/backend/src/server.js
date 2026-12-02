require('dotenv').config();

const express = require('express');
const helmet = require('helmet');
const cors = require('cors');

const { initDb } = require('./db');
const errorHandler = require('./middleware/errorHandler');

const predictionRoutes = require('./routes/predictionRoutes');
const gridRoutes = require('./routes/gridRoutes');
const alertRoutes = require('./routes/alertRoutes');
const assistantRoutes = require('./routes/assistantRoutes');
const modelRoutes = require('./routes/modelRoutes');
const systemRoutes = require('./routes/systemRoutes');

const app = express();
const PORT = process.env.PORT || 4000;

app.use(helmet({
  crossOriginResourcePolicy: { policy: 'cross-origin' },
  contentSecurityPolicy: false
}));

const allowedOrigins = [
  'http://localhost:3000',
  'http://127.0.0.1:3000',
  process.env.FRONTEND_ORIGIN
].filter(Boolean);

app.use(cors({
  origin: (origin, callback) => {

    if (!origin || allowedOrigins.includes(origin)) {
      return callback(null, true);
    }
    return callback(new Error(`CORS policy violation: origin '${origin}' is not allowed.`));
  },
  credentials: true,
  methods: ['GET', 'POST', 'PATCH', 'PUT', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization']
}));

app.use(express.json({ limit: '100kb' }));

app.use((req, res, next) => {
  const start = Date.now();
  res.on('finish', () => {
    const duration = Date.now() - start;
    if (process.env.NODE_ENV !== 'test') {
      console.log(`[${req.method}] ${req.originalUrl} -> ${res.statusCode} (${duration}ms)`);
    }
  });
  next();
});

app.get('/api', (req, res) => {
  res.json({
    name: 'GridSense AI API',
    version: '0.1.0',
    description: 'Grid Stability Risk Predictor for Renewable Energy Integration',
    status: 'ONLINE',
    docs: {
      predictions: '/api/predictions',
      grid_status: '/api/grid/status',
      grid_history: '/api/grid/history',
      alerts: '/api/alerts',
      assistant: '/api/assistant/query',
      model_info: '/api/model/info',
      health: '/api/system/health'
    }
  });
});

app.use('/api/predictions', predictionRoutes);
app.use('/api/grid', gridRoutes);
app.use('/api/alerts', alertRoutes);
app.use('/api/assistant', assistantRoutes);
app.use('/api/model', modelRoutes);
app.use('/api/system', systemRoutes);
app.use('/api/health', (req, res, next) => {

  req.url = '/health';
  systemRoutes(req, res, next);
});

app.use((req, res) => {
  res.status(404).json({
    error: 'NotFound',
    message: `The endpoint ${req.method} ${req.originalUrl} does not exist.`
  });
});

app.use(errorHandler);

async function startServer() {
  await initDb();
  app.listen(PORT, () => {
    console.log(`====================================================`);
    console.log(`  GridSense AI Backend Gateway running on port ${PORT}`);
    console.log(`  Environment: ${process.env.NODE_ENV || 'development'}`);
    console.log(`  Health check: http://localhost:${PORT}/api/health`);
    console.log(`====================================================`);
  });
}

startServer().catch(err => {
  console.error('Failed to start GridSense backend server:', err);
  process.exit(1);
});

module.exports = app;
