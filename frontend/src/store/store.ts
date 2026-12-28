import { configureStore, createSlice } from "@reduxjs/toolkit";
import type { PayloadAction } from "@reduxjs/toolkit";

// --- Auth Slice ---
interface AuthState {
  user: any | null;
  token: string | null;
  isAuthenticated: boolean;
  loading: boolean;
}

const authSlice = createSlice({
  name: "auth",
  initialState: {
    user: JSON.parse(localStorage.getItem("user") || "null"),
    token: localStorage.getItem("token"),
    isAuthenticated: !!localStorage.getItem("token") && localStorage.getItem("token") !== "undefined",
    loading: false,
  } as AuthState,
  reducers: {
    setCredentials: (state, action: PayloadAction<{ user: any; access_token?: string; token?: string; refresh_token?: string; refreshToken?: string }>) => {
      const accessToken = action.payload.access_token || action.payload.token || "";
      const refreshToken = action.payload.refresh_token || action.payload.refreshToken || "";
      state.user = action.payload.user;
      state.token = accessToken;
      state.isAuthenticated = true;
      localStorage.setItem("token", accessToken);
      localStorage.setItem("refreshToken", refreshToken);
      localStorage.setItem("user", JSON.stringify(action.payload.user));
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
  name: "match",
  initialState: {
    liveMatches: [],
    currentMatch: null,
    liveState: null,
  } as MatchState,
  reducers: {
    setLiveMatches: (state, action) => { state.liveMatches = action.payload; },
    setCurrentMatch: (state, action) => { state.currentMatch = action.payload; },
    setLiveState: (state, action) => { state.liveState = action.payload; },
    updateLiveState: (state, action) => { state.liveState = { ...state.liveState, ...action.payload }; },
  },
});

// --- Series Slice ---
interface SeriesState {
  seriesList: any[];
  currentSeries: any | null;
  pointsTable: any[];
  topScorers: any[];
  topWicketTakers: any[];
}

const seriesSlice = createSlice({
  name: "series",
  initialState: {
    seriesList: [],
    currentSeries: null,
    pointsTable: [],
    topScorers: [],
    topWicketTakers: [],
  } as SeriesState,
  reducers: {
    setSeriesList: (state, action) => { state.seriesList = action.payload; },
    setCurrentSeries: (state, action) => { state.currentSeries = action.payload; },
    setPointsTable: (state, action) => { state.pointsTable = action.payload; },
    setTopScorers: (state, action) => { state.topScorers = action.payload; },
    setTopWicketTakers: (state, action) => { state.topWicketTakers = action.payload; },
  },
});

// --- Theme Slice ---
const savedTheme = localStorage.getItem("theme") || "dark";
const themeSlice = createSlice({
  name: "theme",
  initialState: { mode: savedTheme as "dark" | "light" },
  reducers: {
    toggleTheme: (state) => {
      state.mode = state.mode === "dark" ? "light" : "dark";
      localStorage.setItem("theme", state.mode);
      document.documentElement.setAttribute("data-theme", state.mode);
    },
    setTheme: (state, action: PayloadAction<"dark" | "light">) => {
      state.mode = action.payload;
      localStorage.setItem("theme", state.mode);
      document.documentElement.setAttribute("data-theme", state.mode);
    },
  },
});

// --- Notification Slice ---
interface NotificationState {
  subscribedMatchIds: string[];
  alerts: Array<{ id: string; message: string; matchId: string; timestamp: string }>;
}

const notificationSlice = createSlice({
  name: "notifications",
  initialState: {
    subscribedMatchIds: JSON.parse(localStorage.getItem("subscribedMatches") || "[]"),
    alerts: [],
  } as NotificationState,
  reducers: {
    subscribeToMatch: (state, action: PayloadAction<string>) => {
      if (!state.subscribedMatchIds.includes(action.payload)) {
        state.subscribedMatchIds.push(action.payload);
        localStorage.setItem("subscribedMatches", JSON.stringify(state.subscribedMatchIds));
      }
    },
    unsubscribeFromMatch: (state, action: PayloadAction<string>) => {
      state.subscribedMatchIds = state.subscribedMatchIds.filter((id) => id !== action.payload);
      localStorage.setItem("subscribedMatches", JSON.stringify(state.subscribedMatchIds));
    },
    addAlert: (state, action: PayloadAction<{ message: string; matchId: string }>) => {
      state.alerts.unshift({ id: Date.now().toString(), ...action.payload, timestamp: new Date().toISOString() });
      if (state.alerts.length > 20) state.alerts.pop();
    },
    clearAlerts: (state) => { state.alerts = []; },
  },
});

export const { setCredentials, logout } = authSlice.actions;
export const { setLiveMatches, setCurrentMatch, setLiveState, updateLiveState } = matchSlice.actions;
export const { setSeriesList, setCurrentSeries, setPointsTable, setTopScorers, setTopWicketTakers } = seriesSlice.actions;
export const { toggleTheme, setTheme } = themeSlice.actions;
export const { subscribeToMatch, unsubscribeFromMatch, addAlert, clearAlerts } = notificationSlice.actions;

export const matchReducer = matchSlice.reducer;

export const store = configureStore({
  reducer: {
    auth: authSlice.reducer,
    match: matchSlice.reducer,
    series: seriesSlice.reducer,
    theme: themeSlice.reducer,
    notifications: notificationSlice.reducer,
  },
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;