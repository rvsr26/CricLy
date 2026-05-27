import { configureStore, createSlice } from '@reduxjs/toolkit';
import type { PayloadAction } from '@reduxjs/toolkit';

// --- Auth Slice ---
interface AuthState {
  user: any | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
}

const authSlice = createSlice({
  name: 'auth',
  initialState: {
    user: JSON.parse(localStorage.getItem('user') || 'null'),
    token: localStorage.getItem('token'),
    isAuthenticated: !!localStorage.getItem('token'),
    loading: false,
  } as AuthState,
  reducers: {
    setCredentials: (state, action: PayloadAction<{ user: any; token: string; refreshToken: string }>) => {
      state.user = action.payload.user;
      state.token = action.payload.token;
      state.isAuthenticated = true;
      localStorage.setItem('token', action.payload.token);
      localStorage.setItem('refreshToken', action.payload.refreshToken);
      localStorage.setItem('user', JSON.stringify(action.payload.user));
    },
    logout: (state) => {
      state.user = null;
      state.token = null;
      state.isAuthenticated = false;
      localStorage.clear();
    },
  },
});

// --- Match Slice ---
interface MatchState {
  liveMatches: any[];
  currentMatch: any | null;
  liveState: any | null;
}

const matchSlice = createSlice({
  name: 'match',
  initialState: {
    liveMatches: [],
    currentMatch: null,
    liveState: null,
  } as MatchState,
  reducers: {
    setLiveMatches: (state, action) => {
      state.liveMatches = action.payload;
    },
    setCurrentMatch: (state, action) => {
      state.currentMatch = action.payload;
    },
    setLiveState: (state, action) => {
      state.liveState = action.payload;
    },
    updateLiveState: (state, action) => {
      state.liveState = { ...state.liveState, ...action.payload };
    }
  },
});

export const { setCredentials, logout } = authSlice.actions;
export const { setLiveMatches, setCurrentMatch, setLiveState, updateLiveState } = matchSlice.actions;

export const store = configureStore({
  reducer: {
    auth: authSlice.reducer,
    match: matchSlice.reducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;

// add logs to store.ts (2026-05-27 18:44:24 +0530)
