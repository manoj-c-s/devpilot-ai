import { Component, inject, OnInit, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AuthService } from '../../core/services/auth.service';
import { WorkspaceService } from '../../core/services/workspace.service';
import { Workspace } from '../../core/models/workspace.model';
import { AiPromptComponent } from '../ai-prompt/ai-prompt.component';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, FormsModule, AiPromptComponent],
  template: `
    <div class="min-h-screen flex bg-slate-950 text-slate-100 bg-grid-pattern">
      <!-- Sidebar -->
      <aside class="w-64 glass-panel border-r border-slate-800 flex flex-col justify-between z-10">
        <div>
          <!-- Logo & Workspace Selector -->
          <div class="p-5 border-b border-slate-800/80">
            <div class="flex items-center space-x-3 mb-5">
              <div class="w-9 h-9 rounded-xl bg-gradient-to-tr from-indigo-600 to-violet-500 flex items-center justify-center font-bold text-white shadow-lg shadow-indigo-500/20">
                DP
              </div>
              <span class="text-xl font-bold tracking-tight text-white">DevPilot <span class="text-indigo-400">AI</span></span>
            </div>

            <div class="relative">
              <button 
                (click)="toggleWorkspaceMenu()" 
                class="w-full flex items-center justify-between bg-slate-900/80 border border-slate-700/60 rounded-xl px-3.5 py-2.5 text-sm text-left hover:border-indigo-500/50 transition-all duration-200"
              >
                <span class="truncate font-medium text-slate-200">{{ workspaceService.activeWorkspace()?.name || 'Select Workspace' }}</span>
                <span class="text-xs text-slate-400 ml-2">▼</span>
              </button>

              @if (showWorkspaceMenu()) {
                <div class="absolute left-0 right-0 mt-2 bg-slate-900 border border-slate-700/80 rounded-xl shadow-2xl z-20 py-1.5 overflow-hidden backdrop-blur-xl">
                  @for (ws of workspaceService.workspaces(); track ws.id) {
                    <button 
                      (click)="selectWorkspace(ws)"
                      class="w-full text-left px-4 py-2.5 text-sm hover:bg-indigo-600/10 hover:text-indigo-300 flex items-center justify-between transition-colors"
                    >
                      <span class="truncate">{{ ws.name }}</span>
                      @if (ws.id === workspaceService.activeWorkspace()?.id) {
                        <span class="text-xs text-indigo-400 font-bold">✓</span>
                      }
                    </button>
                  }
                  <div class="border-t border-slate-800 mt-1 pt-1">
                    <button 
                      (click)="openCreateModal()"
                      class="w-full text-left px-4 py-2.5 text-xs text-indigo-400 hover:bg-indigo-600/10 font-semibold uppercase tracking-wider transition-colors"
                    >
                      + Create New Workspace
                    </button>
                  </div>
                </div>
              }
            </div>
          </div>

          <!-- Navigation Links -->
          <nav class="p-4 space-y-1.5">
            <button 
              (click)="activeTab.set('dashboard')"
              [class.bg-indigo-600]="activeTab() === 'dashboard'"
              [class.text-white]="activeTab() === 'dashboard'"
              class="w-full text-left flex items-center px-3.5 py-2.5 rounded-xl text-slate-400 hover:bg-slate-800/60 hover:text-slate-200 text-sm transition-all duration-150"
            >
              <span class="mr-3">📊</span> Dashboard
            </button>
            <button 
              (click)="activeTab.set('prompt')"
              [class.bg-indigo-600]="activeTab() === 'prompt'"
              [class.text-white]="activeTab() === 'prompt'"
              class="w-full text-left flex items-center px-3.5 py-2.5 rounded-xl text-slate-400 hover:bg-slate-800/60 hover:text-slate-200 text-sm transition-all duration-150"
            >
              <span class="mr-3">🚀</span> AI Engine
            </button>
          </nav>
        </div>

        <!-- User Profile & Logout -->
        <div class="p-4 border-t border-slate-800/80 flex items-center justify-between">
          <div class="truncate mr-2">
            <p class="text-sm font-semibold truncate text-slate-200">{{ authService.currentUser()?.full_name }}</p>
            <p class="text-xs text-slate-400 truncate">{{ authService.currentUser()?.email }}</p>
          </div>
          <button 
            (click)="authService.logout()" 
            class="text-xs bg-slate-800 hover:bg-red-500/20 hover:text-red-400 text-slate-300 border border-slate-700/60 px-3 py-1.5 rounded-lg transition-all"
          >
            Logout
          </button>
        </div>
      </aside>

      <!-- Main Content Area -->
      <main class="flex-1 flex flex-col min-w-0">
        <!-- Top Navbar -->
        <header class="h-16 border-b border-slate-800/80 glass-panel flex items-center justify-between px-8 sticky top-0 z-10">
          <div class="flex items-center space-x-2">
            <span class="text-xs uppercase tracking-wider text-slate-400 font-semibold">Active Workspace:</span>
            <span class="text-sm font-semibold text-indigo-400 bg-indigo-500/10 border border-indigo-500/20 px-3 py-1 rounded-full">
              {{ workspaceService.activeWorkspace()?.name }}
            </span>
          </div>
        </header>

        <!-- Main Body -->
        <div class="p-8 space-y-6 max-w-7xl">
          @if (activeTab() === 'dashboard') {
            <div class="glass-panel border border-slate-800 rounded-2xl p-8 glow-indigo relative overflow-hidden">
              <h2 class="text-3xl font-extrabold text-white tracking-tight mb-2">Welcome to DevPilot AI 🎉</h2>
              <p class="text-slate-400 text-sm max-w-2xl mb-6">
                Your workspace platform is active. Switch to the <strong>AI Engine</strong> tab on the left to start generating code streams!
              </p>
              <div class="grid grid-cols-1 md:grid-cols-3 gap-5">
                <div class="bg-slate-900/80 p-5 rounded-xl border border-slate-800">
                  <p class="text-xs text-slate-400 font-semibold uppercase tracking-wider">Account Status</p>
                  <p class="text-base font-semibold text-emerald-400 mt-2">Active</p>
                </div>
                <div class="bg-slate-900/80 p-5 rounded-xl border border-slate-800">
                  <p class="text-xs text-slate-400 font-semibold uppercase tracking-wider">Total Workspaces</p>
                  <p class="text-2xl font-bold text-indigo-400 mt-1">{{ workspaceService.workspaces().length }}</p>
                </div>
                <div class="bg-slate-900/80 p-5 rounded-xl border border-slate-800">
                  <p class="text-xs text-slate-400 font-semibold uppercase tracking-wider">Active Workspace</p>
                  <p class="text-base font-mono text-slate-300 mt-2 truncate">{{ workspaceService.activeWorkspace()?.slug }}</p>
                </div>
              </div>
            </div>
          } @else if (activeTab() === 'prompt') {
            <app-ai-prompt></app-ai-prompt>
          }
        </div>
      </main>

      <!-- Create Workspace Modal -->
      @if (showModal()) {
        <div class="fixed inset-0 bg-slate-950/80 backdrop-blur-md flex items-center justify-center p-4 z-50">
          <div class="glass-panel border border-slate-700/80 rounded-2xl p-6 max-w-md w-full shadow-2xl glow-indigo">
            <h3 class="text-xl font-bold text-white mb-1">Create New Workspace</h3>
            <form (ngSubmit)="onCreateWorkspace()">
              <input 
                type="text" 
                [(ngModel)]="newWorkspaceName" 
                name="newWorkspaceName" 
                required 
                class="w-full bg-slate-900 border border-slate-700/80 rounded-xl px-4 py-2.5 text-slate-200 my-4 focus:outline-none focus:border-indigo-500"
                placeholder="e.g. Mobile App Dev"
              />
              <div class="flex justify-end space-x-3">
                <button type="button" (click)="showModal.set(false)" class="px-4 py-2 bg-slate-800 text-slate-300 rounded-xl text-xs">Cancel</button>
                <button type="submit" class="px-4 py-2 bg-indigo-600 text-white rounded-xl text-xs font-semibold">Create</button>
              </div>
            </form>
          </div>
        </div>
      }
    </div>
  `
})
export class DashboardComponent implements OnInit {
  authService = inject(AuthService);
  workspaceService = inject(WorkspaceService);

  activeTab = signal<'dashboard' | 'prompt'>('dashboard');
  showWorkspaceMenu = signal(false);
  showModal = signal(false);
  newWorkspaceName = '';

  ngOnInit(): void {
    this.workspaceService.loadWorkspaces().subscribe();
  }

  toggleWorkspaceMenu(): void {
    this.showWorkspaceMenu.update(v => !v);
  }

  selectWorkspace(ws: Workspace): void {
    this.workspaceService.setActiveWorkspace(ws);
    this.showWorkspaceMenu.set(false);
  }

  openCreateModal(): void {
    this.showWorkspaceMenu.set(false);
    this.showModal.set(true);
  }

  onCreateWorkspace(): void {
    if (!this.newWorkspaceName.trim()) return;
    this.workspaceService.createWorkspace(this.newWorkspaceName).subscribe({
      next: () => {
        this.newWorkspaceName = '';
        this.showModal.set(false);
      }
    });
  }
}
