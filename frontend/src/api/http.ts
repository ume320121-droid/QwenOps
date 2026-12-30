
import axios from 'axios'

const http = axios.create({
  // 通过 Vite 代理转发到 FastAPI
  baseURL: '/api',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
})

export default http
