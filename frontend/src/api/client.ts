import axios from 'axios';
import appConfig from '../../app.json';
import { storage } from '../utils/storage';

const apiUrl = appConfig.expo.extra.apiUrl;

export const apiClient = axios.create({ baseURL: apiUrl });

apiClient.interceptors.request.use(async config => {
  const raw = await storage.getItem('auth_token');
  if (raw) {
    const session = JSON.parse(raw) as { token: string };
    config.headers.Authorization = `Bearer ${session.token}`;
  }
  return config;
});
