export interface CheckUsernameRequest {
  username: string;
}

export interface CheckUsernameResponse {
  username: string;
  available: boolean;
}

export interface RegisterRequest {
  username: string;
  password: string;
  email: string;
  full_name: string;
}

export interface RegisterResponse {
  message: string;
  username: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  message: string;
  user_id: number;
  username: string;
  full_name: string;
  session_token: string;
  expires_at: string;
}
