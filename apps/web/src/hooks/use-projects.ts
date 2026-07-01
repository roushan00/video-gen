"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { api } from "@/lib/api";
import type { Project, Scene } from "@/types/video";

export function useProjects() {
  return useQuery({
    queryKey: ["projects"],
    queryFn: () => api.get<Project[]>("/api/v1/projects"),
    refetchInterval: 5_000,
  });
}

export function useProject(id: string) {
  return useQuery({
    queryKey: ["projects", id],
    queryFn: () => api.get<Project>(`/api/v1/projects/${id}`),
    refetchInterval: 5_000,
  });
}

export function useScenes(id: string) {
  return useQuery({
    queryKey: ["scenes", id],
    queryFn: () => api.get<Scene[]>(`/api/v1/projects/${id}/scenes`),
    refetchInterval: 5_000,
  });
}

export function useCreateProject() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (vars: {
      title: string; kind: string; brief?: string; script?: string; target_duration_s: number;
    }) => api.post<Project>("/api/v1/projects", vars),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["projects"] }),
  });
}

export function useEditScene(projectId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (vars: { sceneId: string; narration?: string; visual_prompt?: string; visual_type?: string }) =>
      api.patch<Scene>(`/api/v1/projects/${projectId}/scenes/${vars.sceneId}`, {
        narration: vars.narration,
        visual_prompt: vars.visual_prompt,
        visual_type: vars.visual_type,
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["scenes", projectId] }),
  });
}

export function useApprove(projectId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post<Project>(`/api/v1/projects/${projectId}/approve`, {}),
    onSuccess: () => qc.invalidateQueries(),
  });
}

export function useRetry(projectId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: () => api.post<Project>(`/api/v1/projects/${projectId}/retry`, {}),
    onSuccess: () => qc.invalidateQueries(),
  });
}
