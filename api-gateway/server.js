const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const morgan = require('morgan');
const compression = require('compression');
const axios = require('axios');
const dotenv = require('dotenv');

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3000;

// Python API URL - USE YOUR IP!
const PYTHON_API = 'http://172.20.34.71:5000';

// Middleware - DISABLE CSP for development
app.use(helmet({
    contentSecurityPolicy: false,
    crossOriginEmbedderPolicy: false,
    crossOriginOpenerPolicy: false,
    crossOriginResourcePolicy: false,
    originAgentCluster: false,
    referrerPolicy: false,
    xContentTypeOptions: false,
    xDnsPrefetchControl: false,
    xDownloadOptions: false,
    xFrameOptions: false,
    xPermittedCrossDomainPolicies: false
}));
app.use(cors());
app.use(compression());
app.use(morgan('combined'));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Serve static files (frontend)
app.use(express.static('../frontend'));

// ============================================================
// PROXY ROUTES - Forward requests to Python
// ============================================================

// Health check
app.get('/health', async (req, res) => {
    try {
        const response = await axios.get(`${PYTHON_API}/health`);
        res.json({
            status: 'healthy',
            gateway: 'OK',
            python: response.data
        });
    } catch (error) {
        res.status(503).json({
            status: 'degraded',
            gateway: 'OK',
            python: 'unavailable',
            error: error.message
        });
    }
});

// Proxy /ask to Python
app.post('/ask', async (req, res) => {
    try {
        console.log('📤 Proxying to Python:', req.body);
        const response = await axios.post(`${PYTHON_API}/ask`, req.body, {
            headers: { 'Content-Type': 'application/json' }
        });
        console.log('📥 Python response:', response.data);
        res.json(response.data);
    } catch (error) {
        console.error('❌ Python error:', error.message);
        res.status(500).json({
            error: 'Python server not reachable',
            message: error.message,
            details: error.response?.data || 'No additional details'
        });
    }
});

// Proxy /chat to Python
app.post('/chat', async (req, res) => {
    try {
        const response = await axios.post(`${PYTHON_API}/chat`, req.body);
        res.json(response.data);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Proxy /reset to Python
app.post('/reset', async (req, res) => {
    try {
        const response = await axios.post(`${PYTHON_API}/reset`, req.body);
        res.json(response.data);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Proxy /stats to Python
app.get('/stats', async (req, res) => {
    try {
        const response = await axios.get(`${PYTHON_API}/stats`);
        res.json(response.data);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// ============================================================
// START SERVER
// ============================================================

app.listen(PORT, () => {
    console.log(`🚀 API Gateway running on http://localhost:${PORT}`);
    console.log(`📡 Python API: ${PYTHON_API}`);
    console.log(`✅ Ready to handle requests`);
    console.log(`🌐 Open: http://localhost:${PORT}`);
});

console.log('✅ Server started successfully on port', PORT);