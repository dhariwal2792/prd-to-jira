'use client';

import { Epic } from '@/lib/types';
import { Button } from '@/components/ui/button';
import { Plus, Loader2 } from 'lucide-react';

interface BottomBarProps {
  epics: Epic[];
  onAddEpic: () => void;
  onPushToJira: () => void;
  isJiraConfigured: boolean;
  isPushing?: boolean;
}

export function BottomBar({ epics, onAddEpic, onPushToJira, isJiraConfigured, isPushing = false }: BottomBarProps) {
  const totalStories = epics.reduce((sum, epic) => sum + epic.stories.length, 0);

  return (
    <div className="sticky bottom-0 border-t border-gray-200 dark:border-gray-800 bg-white/80 dark:bg-[#18181b]/80 backdrop-blur-lg">
      <div className="container mx-auto px-6 py-4">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-3">
          {/* Left: Add Epic */}
          <Button variant="secondary" onClick={onAddEpic} className="gap-2 w-full sm:w-auto">
            <Plus className="h-4 w-4" />
            Add Epic
          </Button>

          {/* Center: Summary */}
          <div className="text-sm text-muted-foreground text-center">
            {epics.length} {epics.length === 1 ? 'Epic' : 'Epics'}, {totalStories}{' '}
            {totalStories === 1 ? 'Story' : 'Stories'}
          </div>

          {/* Right: Push to Jira */}
          <Button
            onClick={onPushToJira}
            disabled={!isJiraConfigured || isPushing}
            className="gap-2 w-full sm:w-auto"
          >
            {isPushing ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Pushing to Jira...
              </>
            ) : (
              'Push to Jira'
            )}
          </Button>
        </div>
      </div>
    </div>
  );
}
