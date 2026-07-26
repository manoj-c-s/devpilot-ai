import { Injectable, signal, inject } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable, tap } from 'rxjs';
import { environment } from '../../../environments/environment';
import { ApiResponse } from '../models/auth.model';
import { Workspace } from '../models/workspace.model';

@Injectable({
  providedIn: 'root'
})
export class WorkspaceService {
  private http = inject(HttpClient);

  workspaces = signal<Workspace[]>([]);
  activeWorkspace = signal<Workspace | null>(null);

  loadWorkspaces(): Observable<ApiResponse<Workspace[]>> {
    return this.http.get<ApiResponse<Workspace[]>>(`${environment.apiUrl}/workspaces`).pipe(
      tap(res => {
        if (res.success && res.data) {
          this.workspaces.set(res.data);
          if (!this.activeWorkspace() && res.data.length > 0) {
            this.activeWorkspace.set(res.data[0]);
          }
        }
      })
    );
  }

  createWorkspace(name: string): Observable<ApiResponse<Workspace>> {
    return this.http.post<ApiResponse<Workspace>>(`${environment.apiUrl}/workspaces`, { name }).pipe(
      tap(res => {
        if (res.success && res.data) {
          this.workspaces.update(ws => [...ws, res.data]);
          this.activeWorkspace.set(res.data);
        }
      })
    );
  }

  setActiveWorkspace(workspace: Workspace): void {
    this.activeWorkspace.set(workspace);
  }
}
