import axios from 'axios';
import { Platform } from 'react-native';

let API_BASE = 'http://127.0.0.1:8000/api/'; // default for web
if (Platform.OS === 'android') {
  API_BASE = 'http://10.0.2.2:8000/api/'; // Android emulator
} else if (Platform.OS === 'ios') {
  API_BASE = 'http://localhost:8000/api/'; // iOS simulator
}

// small wrapper to show errors more clearly
const safePost = async (url: string, body: any) => {
  try {
    const res = await axios.post(API_BASE + url, body, { timeout: 10000 });
    return res;
  } catch (err: any) {
    // normalize error info
    const info = {
      message: err.message,
      code: err.code,
      status: err.response?.status,
      data: err.response?.data,
    };
    // rethrow a descriptive error
    throw new Error(JSON.stringify(info));
  }
};

export const getJobs = () => axios.get(`${API_BASE}jobs/`);
export const postFilter = (skills: string[], max_results = 10) =>
  safePost('filter-jobs/', { skills, max_results });
