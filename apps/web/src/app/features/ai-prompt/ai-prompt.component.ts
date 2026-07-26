import { Component, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AiService } from '../../core/services/ai.service';
import { WorkspaceService } from '../../core/services/workspace.service';

@Component({
  selector: 'app-ai-prompt',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="space-y-6">
      <div class="glass-panel border border-slate-800 rounded-2xl p-6 glow-indigo">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h3 class="text-xl font-bold text-white">AI Code & Workflow Generator</h3>
            <p class="text-xs text-slate-400">Stream TypeScript, Angular components, or API boilerplate for your workspace.</p>
          </div>
          <span class="text-xs font-semibold text-indigo-400 bg-indigo-500/10 border border-indigo-500/20 px-3 py-1 rounded-full">
            DevPilot Engine v1.0
          </span>
        </div>

        <!-- Prompt Input Form -->
        <form (ngSubmit)="onGenerate()" class="space-y-4">
          <div>
            <textarea
              [(ngModel)]="promptText"
              name="promptText"
              rows="3"
              required
              [disabled]="isGenerating()"
              class="w-full bg-slate-900/90 border border-slate-700/80 rounded-xl p-4 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-500 transition-colors"
              placeholder="e.g. Generate an Angular service for managing user preferences with local storage fallback..."
            ></textarea>
          </div>

          <div class="flex justify-between items-center">
            <span class="text-xs text-slate-500">Target Workspace: {{ workspaceService.activeWorkspace()?.name }}</span>
            <button
              type="submit"
              [disabled]="isGenerating() || !promptText.trim()"
              class="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs rounded-xl shadow-lg shadow-indigo-600/30 transition-all disabled:opacity-50 flex items-center space-x-2"
            >
              @if (isGenerating()) {
                <span class="w-2 h-2 rounded-full bg-white animate-ping"></span>
                <span>Generating Stream...</span>
              } @else {
                <span>🚀 Generate Code</span>
              }
            </button>
          </div>
        </form>
      </div>

      <!-- Real-time Streaming Output Display -->
      @if (generatedCode() || isGenerating()) {
        <div class="glass-panel border border-slate-800 rounded-2xl overflow-hidden shadow-2xl">
          <div class="bg-slate-900/90 border-b border-slate-800 px-6 py-3 flex items-center justify-between">
            <div class="flex items-center space-x-2">
              <div class="w-3 h-3 rounded-full bg-red-500/80"></div>
              <div class="w-3 h-3 rounded-full bg-yellow-500/80"></div>
              <div class="w-3 h-3 rounded-full bg-emerald-500/80"></div>
              <span class="text-xs font-mono text-slate-400 ml-2">generated-output.ts</span>
            </div>
            <button 
              (click)="copyCode()" 
              class="text-xs bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 px-3 py-1 rounded-lg transition-colors"
            >
              {{ copied() ? '✓ Copied' : 'Copy Code' }}
            </button>
          </div>
          <div class="p-6 bg-slate-950 font-mono text-xs text-indigo-300 leading-relaxed overflow-x-auto min-h-[200px] whitespace-pre-wrap">
            {{ generatedCode() }}<span class="animate-pulse font-bold text-indigo-400">|</span>
          </div>
        </div>
      }
    </div>
  `
})
export class AiPromptComponent {
  private aiService = inject(AiService);
  workspaceService = inject(WorkspaceService);

  promptText = '';
  generatedCode = signal('');
  isGenerating = signal(false);
  copied = signal(false);

  async onGenerate(): Promise<void> {
    if (!this.promptText.trim() || this.isGenerating()) return;

    this.isGenerating.set(true);
    this.generatedCode.set('');
    this.copied.set(false);

    try {
      const activeWs = this.workspaceService.activeWorkspace()?.name || '';
      const stream = this.aiService.streamPrompt(this.promptText, activeWs);

      for await (const chunk of stream) {
        this.generatedCode.update(current => current + chunk);
      }
    } catch (err) {
      console.error(err);
      this.generatedCode.set('// Error streaming response from DevPilot AI Engine.');
    } finally {
      this.isGenerating.set(false);
    }
  }

  copyCode(): void {
    navigator.clipboard.writeText(this.generatedCode());
    this.copied.set(true);
    setTimeout(() => this.copied.set(false), 2000);
  }
}
