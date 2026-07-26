import { Injectable, inject } from '@angular/core';
import { AuthService } from './auth.service';
import { environment } from '../../../environments/environment';

@Injectable({
  providedIn: 'root'
})
export class AiService {
  private authService = inject(AuthService);

  async *streamPrompt(prompt: string, context: string = ""): AsyncGenerator<string, void, unknown> {
    const token = this.authService.getToken();
    
    const response = await fetch(`${environment.apiUrl}/ai/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({ prompt, context })
    });

    if (!response.ok || !response.body) {
      throw new Error('Failed to connect to AI Engine.');
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      yield decoder.decode(value, { stream: true });
    }
  }
}
