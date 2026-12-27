import { Service } from '@angular/core';
import { environment } from '../../environments/environment';


@Service()
export class Auth {}

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { CheckUsernameRequest, CheckUsernameResponse, RegisterRequest, RegisterResponse, LoginRequest, LoginResponse } from '../models/auth.model';

@Injectable({
  providedIn: 'root'
})
export class AuthService {
  private readonly apiUrl = `${environment.apiUrl}/auth`;  

  constructor(private http: HttpClient) {}

  checkUsername(data: CheckUsernameRequest): Observable<CheckUsernameResponse> {
    return this.http.post<CheckUsernameResponse>(`${this.apiUrl}/check-username`, data);
  }

  register(data: RegisterRequest): Observable<RegisterResponse> {
    return this.http.post<RegisterResponse>(`${this.apiUrl}/register`, data);
  }

  login(data: LoginRequest): Observable<LoginResponse> {
    return this.http.post<LoginResponse>(`${this.apiUrl}/login`, data);
  }
}

