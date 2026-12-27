
import { HttpInterceptorFn } from '@angular/common/http';
import { inject } from '@angular/core';
import { SessionService } from '../services/session.service';
import { environment } from '../../environments/environment';

const API_BASE_URL = `${environment.apiUrl}`;

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = inject(SessionService).getToken();

  if (!token || !req.url.startsWith(API_BASE_URL)) {
    return next(req);
  }

  return next(req.clone({ setHeaders: { Authorization: `Bearer ${token}` } }));
};

