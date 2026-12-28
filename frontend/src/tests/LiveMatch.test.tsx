import React from 'react';
import { render, screen } from '@testing-library/react';
import { Provider } from 'react-redux';
import { configureStore } from '@reduxjs/toolkit';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { matchReducer } from '../store/store';
import LiveMatch from '../pages/LiveMatch';

import { vi } from 'vitest';

// Mocking useWebSocket and API
vi.mock('../hooks/useWebSocket', () => ({
  useWebSocket: () => ({ status: 'connected' })
}));

vi.mock('../services/api', () => ({
  default: { get: vi.fn(() => Promise.resolve({ data: [] })) }
}));

// Mock Recharts to avoid ResizeObserver errors in JSDOM
vi.mock('recharts', async () => {
  const Original = await vi.importActual('recharts') as any;
  return {
    ...Original,
    ResponsiveContainer: ({ children }: any) => <div>{children}</div>
  };
});

const renderWithProviders = (ui: React.ReactElement, {
  preloadedState = {},
  store = configureStore({ reducer: { match: matchReducer }, preloadedState }),
} = {}) => {
  return render(
    <Provider store={store}>
      <MemoryRouter initialEntries={['/match/test-id']}>
        <Routes>
          <Route path="/match/:id" element={ui} />
        </Routes>
      </MemoryRouter>
    </Provider>
  );
};

describe('LiveMatch Component', () => {
  it('shows loading state initially if no state is present', () => {
    renderWithProviders(<LiveMatch />);
    expect(screen.getByText('PULSE INITIALIZING...')).toBeInTheDocument();
  });

  it('renders correctly when live state is present', () => {
    renderWithProviders(<LiveMatch />, {
      preloadedState: {
        match: {
          liveState: {
            match_id: 'test-id',
            status: 'LIVE',
            score: 150,
            wickets: 2,
            overs: 15.4,
            extras: 10,
            target: 200,
            required_runs: 50,
            required_rr: 11.5,
            current_rr: 9.7,
            team1_win_prob: 0.65,
            team2_win_prob: 0.35,
            striker_name: 'Rohit Sharma',
            striker_runs: 45,
            striker_balls: 30,
            non_striker_name: 'Suryakumar Yadav',
            non_striker_runs: 10,
            non_striker_balls: 5,
            bowler_name: 'Jasprit Bumrah',
            bowler_overs: 3,
            bowler_runs: 15,
            bowler_wickets: 1,
            last_commentary: 'Great shot for four!',
            over_summary: ['1', 'W', '4']
          }
        }
      }
    });

    expect(screen.getByText('150/2')).toBeInTheDocument();
    expect(screen.getByText('(15.4)')).toBeInTheDocument();
    expect(screen.getByText('NEED 50 RUNS')).toBeInTheDocument();
    expect(screen.getByText('Rohit Sharma*')).toBeInTheDocument();
    expect(screen.getByText('Suryakumar Yadav')).toBeInTheDocument();
  });
});
