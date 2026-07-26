import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router, RouterLink } from '@angular/router';
import { AuthService } from '../../../core/services/auth.service';

@Component({
  selector: 'app-register',
  standalone: true,
  imports: [CommonModule, FormsModule, RouterLink],
  template: `
    <div class="min-h-screen flex items-center justify-center bg-slate-900 text-white p-4">
      <div class="max-w-md w-full bg-slate-800 rounded-xl shadow-2xl p-8 border border-slate-700">
        <h2 class="text-3xl font-bold text-center text-indigo-400 mb-2">DevPilot AI</h2>
        <p class="text-slate-400 text-center text-sm mb-6">Create your workspace account</p>

        @if (errorMessage()) {
          <div class="bg-red-500/10 border border-red-500/50 text-red-400 text-sm p-3 rounded-lg mb-4">
            {{ errorMessage() }}
          </div>
        }

        <form (ngSubmit)="onRegister()" class="space-y-4">
          <div>
            <label class="block text-xs uppercase tracking-wider text-slate-400 font-semibold mb-1">Full Name</label>
            <input
              type="text"
              [(ngModel)]="fullName"
              name="fullName"
              required
              class="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-slate-200 focus:outline-none focus:border-indigo-500 transition-colors"
              placeholder="Jane Doe"
            />
          </div>

          <div>
            <label class="block text-xs uppercase tracking-wider text-slate-400 font-semibold mb-1">Email</label>
            <input
              type="email"
              [(ngModel)]="email"
              name="email"
              required
              class="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-slate-200 focus:outline-none focus:border-indigo-500 transition-colors"
              placeholder="you@domain.com"
            />
          </div>

          <div>
            <label class="block text-xs uppercase tracking-wider text-slate-400 font-semibold mb-1">Password</label>
            <input
              type="password"
              [(ngModel)]="password"
              name="password"
              required
              class="w-full bg-slate-900 border border-slate-700 rounded-lg px-4 py-2.5 text-slate-200 focus:outline-none focus:border-indigo-500 transition-colors"
              placeholder="••••••••"
            />
          </div>

          <button
            type="submit"
            [disabled]="loading()"
            class="w-full bg-indigo-600 hover:bg-indigo-500 text-white font-medium py-2.5 rounded-lg transition-colors duration-200 shadow-lg shadow-indigo-600/30 disabled:opacity-50"
          >
            {{ loading() ? 'Creating account...' : 'Get Started' }}
          </button>
        </form>

        <p class="mt-6 text-center text-sm text-slate-400">
          Already have an account?
          <a routerLink="/auth/login" class="text-indigo-400 hover:underline">Sign In</a>
        </p>
      </div>
    </div>
  `
})
export class RegisterComponent {
  private authService = inject(AuthService);
  private router = inject(Router);

  fullName = '';
  email = '';
  password = '';
  loading = signal(false);
  errorMessage = signal<string | null>(null);

  onRegister(): void {
    this.loading.set(true);
    this.errorMessage.set(null);

    this.authService.register({ full_name: this.fullName, email: this.email, password: this.password }).subscribe({
      next: (res) => {
        if (res.success) {
          this.authService.login({ email: this.email, password: this.password }).subscribe({
            next: () => {
              this.loading.set(false);
              this.router.navigate(['/dashboard']);
            },
            error: () => {
              this.loading.set(false);
              this.router.navigate(['/auth/login']);
            }
          });
        }
      },
      error: (err) => {
        this.loading.set(false);
        this.errorMessage.set(err.error?.error || 'Registration failed.');
      }
    });
  }
}
