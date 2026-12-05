
import { Injectable } from '@angular/core';
import { LoginResponse } from '../models/auth.model';

const SESSION_KEY = 'extano_session';

@Injectable({ providedIn: 'root' })
export class SessionService {
  saveSession(response: LoginResponse, rememberMe: boolean): void {
    this.clearSession();

    const storage = rememberMe ? localStorage : sessionStorage;
    storage.setItem(SESSION_KEY, JSON.stringify({
      user_id: response.user_id,
      username: response.username,
      full_name: response.full_name,
      session_token: response.session_token,
      expires_at: response.expires_at
    }));
  }

  getSession(): LoginResponse | null {
    try {
      const raw = sessionStorage.getItem(SESSION_KEY) || localStorage.getItem(SESSION_KEY);
      if (!raw) return null;

      const session = JSON.parse(raw) as LoginResponse;
      if (new Date(session.expires_at).getTime() <= Date.now()) {
        this.clearSession();
        return null;
      }

      return session;
    } catch {
      this.clearSession();
      return null;
    }
  }

  getToken(): string | null {
    return this.getSession()?.session_token ?? null;
  }

  isAuthenticated(): boolean {
    return this.getToken() !== null;
  }

  clearSession(): void {
    localStorage.removeItem(SESSION_KEY);
    sessionStorage.removeItem(SESSION_KEY);
  }
}

