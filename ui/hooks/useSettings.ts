"use client";

import { useState, useEffect } from "react";

export interface JiraSettings {
  baseUrl: string;
  projectKey: string;
  apiToken: string;
  userEmail: string;
}

const SETTINGS_KEY = "prd-jira-settings";

const defaultSettings: JiraSettings = {
  baseUrl: "",
  projectKey: "",
  apiToken: "",
  userEmail: "",
};

export function useSettings() {
  const [settings, setSettings] = useState<JiraSettings>(defaultSettings);
  const [isLoaded, setIsLoaded] = useState(false);

  useEffect(() => {
    // Load settings from localStorage on mount
    const stored = localStorage.getItem(SETTINGS_KEY);
    if (stored) {
      try {
        const parsed = JSON.parse(stored);
        setSettings(parsed);
      } catch (error) {
        console.error("Failed to parse settings:", error);
      }
    }
    setIsLoaded(true);
  }, []);

  const saveSettings = (newSettings: JiraSettings) => {
    setSettings(newSettings);
    localStorage.setItem(SETTINGS_KEY, JSON.stringify(newSettings));
  };

  const clearSettings = () => {
    setSettings(defaultSettings);
    localStorage.removeItem(SETTINGS_KEY);
  };

  const isConfigured = Boolean(
    settings.baseUrl &&
    settings.projectKey &&
    settings.apiToken &&
    settings.userEmail
  );

  return {
    settings,
    saveSettings,
    clearSettings,
    isConfigured,
    isLoaded,
  };
}
