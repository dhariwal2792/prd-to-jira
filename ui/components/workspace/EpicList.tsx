'use client';

import { Epic, Story } from '@/lib/types';
import { EpicCard } from './EpicCard';
import {
  DndContext,
  closestCenter,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  DragEndEvent,
} from '@dnd-kit/core';
import {
  arrayMove,
  SortableContext,
  sortableKeyboardCoordinates,
  verticalListSortingStrategy,
} from '@dnd-kit/sortable';

interface EpicListProps {
  epics: Epic[];
  onUpdateEpic: (epic: Epic) => void;
  onDeleteEpic: (epicId: string) => void;
  onAddStory: (epicId: string) => void;
  onUpdateStory: (story: Story) => void;
  onDeleteStory: (storyId: string) => void;
  onReorderEpics: (epics: Epic[]) => void;
  onReorderStories: (epicId: string, stories: Story[]) => void;
}

export function EpicList({
  epics,
  onUpdateEpic,
  onDeleteEpic,
  onAddStory,
  onUpdateStory,
  onDeleteStory,
  onReorderEpics,
  onReorderStories,
}: EpicListProps) {
  const sensors = useSensors(
    useSensor(PointerSensor),
    useSensor(KeyboardSensor, {
      coordinateGetter: sortableKeyboardCoordinates,
    })
  );

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;

    if (over && active.id !== over.id) {
      const oldIndex = epics.findIndex((epic) => epic.id === active.id);
      const newIndex = epics.findIndex((epic) => epic.id === over.id);

      const reorderedEpics = arrayMove(epics, oldIndex, newIndex).map(
        (epic, index) => ({
          ...epic,
          order: index,
        })
      );

      onReorderEpics(reorderedEpics);
    }
  };

  return (
    <DndContext
      sensors={sensors}
      collisionDetection={closestCenter}
      onDragEnd={handleDragEnd}
    >
      <SortableContext
        items={epics.map((epic) => epic.id)}
        strategy={verticalListSortingStrategy}
      >
        <div className="space-y-4">
          {epics.map((epic, epicIndex) => (
            <EpicCard
              key={epic.id}
              epic={epic}
              epicIndex={epicIndex}
              onUpdate={onUpdateEpic}
              onDelete={onDeleteEpic}
              onAddStory={onAddStory}
              onUpdateStory={onUpdateStory}
              onDeleteStory={onDeleteStory}
              onReorderStories={onReorderStories}
            />
          ))}
        </div>
      </SortableContext>
    </DndContext>
  );
}
