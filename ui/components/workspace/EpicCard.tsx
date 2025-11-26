'use client';

import { Epic, Story } from '@/lib/types';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { GripVertical, Plus } from 'lucide-react';
import { EditableTitle } from './EditableTitle';
import { EditableSelect } from './EditableSelect';
import { EditableTextarea } from './EditableTextarea';
import { EditableLabels } from './EditableLabels';
import { StoryCard } from './StoryCard';
import { ConfirmDialog } from '@/components/shared/ConfirmDialog';
import { useState } from 'react';
import { useSortable } from '@dnd-kit/sortable';
import { CSS } from '@dnd-kit/utilities';
import { motion, AnimatePresence } from 'framer-motion';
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

interface EpicCardProps {
  epic: Epic;
  epicIndex: number;
  onUpdate: (epic: Epic) => void;
  onDelete: (epicId: string) => void;
  onAddStory: (epicId: string) => void;
  onUpdateStory: (story: Story) => void;
  onDeleteStory: (storyId: string) => void;
  onReorderStories?: (epicId: string, stories: Story[]) => void;
}

const PRIORITY_OPTIONS = [
  { value: 'high', label: 'High' },
  { value: 'medium', label: 'Medium' },
  { value: 'low', label: 'Low' },
];

export function EpicCard({ epic, epicIndex, onUpdate, onDelete, onAddStory, onUpdateStory, onDeleteStory, onReorderStories }: EpicCardProps) {
  const [isHovered, setIsHovered] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);

  const {
    attributes,
    listeners,
    setNodeRef,
    transform,
    transition,
    isDragging,
  } = useSortable({ id: epic.id });

  const style = {
    transform: CSS.Transform.toString(transform),
    transition,
    opacity: isDragging ? 0.5 : 1,
  };

  const storySensors = useSensors(
    useSensor(PointerSensor),
    useSensor(KeyboardSensor, {
      coordinateGetter: sortableKeyboardCoordinates,
    })
  );

  const handleStoryDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;

    if (over && active.id !== over.id && onReorderStories) {
      const oldIndex = epic.stories.findIndex((story) => story.id === active.id);
      const newIndex = epic.stories.findIndex((story) => story.id === over.id);

      const reorderedStories = arrayMove(epic.stories, oldIndex, newIndex).map(
        (story, index) => ({
          ...story,
          order: index,
        })
      );

      onReorderStories(epic.id, reorderedStories);
    }
  };

  const handleDelete = () => {
    onDelete(epic.id);
    setShowDeleteConfirm(false);
  };

  return (
    <>
    <motion.div
      ref={setNodeRef}
      style={style}
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, scale: 0.95 }}
      transition={{ duration: 0.2 }}
    >
      <Card
        className={`
          border bg-card shadow-sm hover:shadow-md
          transition-all duration-200 ease-out
          ${isDragging ? 'shadow-lg scale-[1.02]' : ''}
          ${isHovered ? 'border-muted-foreground/20' : 'border-border'}
        `}
        onMouseEnter={() => setIsHovered(true)}
        onMouseLeave={() => setIsHovered(false)}
      >
        <div className="p-6">
          <div className="flex items-start gap-3">
            {/* Drag Handle */}
            <motion.div
              {...attributes}
              {...listeners}
              initial={{ opacity: 0 }}
              animate={{ opacity: isHovered ? 1 : 0 }}
              transition={{ duration: 0.15 }}
              className="mt-1 text-muted-foreground cursor-grab active:cursor-grabbing hover:text-foreground transition-colors"
            >
              <GripVertical className="h-6 w-6" />
            </motion.div>

            {/* Content */}
            <div className="flex-1 min-w-0">
              {/* Title */}
              <EditableTitle
                value={epic.title}
                onChange={(title) => onUpdate({ ...epic, title })}
                className="text-2xl font-semibold tracking-tight"
                as="h2"
              />

              {/* Meta Row */}
              <div className="flex flex-wrap items-center gap-4 mt-3 text-sm">
                <div className="flex items-center gap-2">
                  <span className="text-muted-foreground font-medium">Priority:</span>
                  <EditableSelect
                    value={epic.priority}
                    onChange={(priority) => onUpdate({ ...epic, priority: priority as 'high' | 'medium' | 'low' })}
                    options={PRIORITY_OPTIONS}
                  />
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-muted-foreground font-medium">Labels:</span>
                  <EditableLabels
                    value={epic.labels}
                    onChange={(labels) => onUpdate({ ...epic, labels })}
                  />
                </div>
              </div>

              {/* Description */}
              <motion.div
                className="mt-4"
                initial={false}
                animate={{ opacity: 1 }}
                transition={{ duration: 0.15 }}
              >
                <EditableTextarea
                  value={epic.description}
                  onChange={(description) => onUpdate({ ...epic, description })}
                  placeholder="Add epic description..."
                />
              </motion.div>

              {/* Stories Section */}
              <div className="mt-6">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-base font-semibold text-foreground/90">
                    Stories <span className="text-muted-foreground font-normal">({epic.stories.length})</span>
                  </h3>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => onAddStory(epic.id)}
                    className="gap-2 h-8 hover:bg-accent/80 transition-smooth"
                  >
                    <Plus className="h-4 w-4" />
                    Add Story
                  </Button>
                </div>

                <AnimatePresence mode="popLayout">
                  {epic.stories.length === 0 ? (
                    <motion.div
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      exit={{ opacity: 0 }}
                      className="text-center py-8 text-muted-foreground text-sm"
                    >
                      No stories yet. Add one to get started.
                    </motion.div>
                  ) : (
                    <DndContext
                      sensors={storySensors}
                      collisionDetection={closestCenter}
                      onDragEnd={handleStoryDragEnd}
                    >
                      <SortableContext
                        items={epic.stories.map((story) => story.id)}
                        strategy={verticalListSortingStrategy}
                      >
                        <div className="space-y-2">
                          {epic.stories.map((story, storyIndex) => (
                            <StoryCard
                              key={story.id}
                              story={story}
                              epicIndex={epicIndex}
                              storyIndex={storyIndex}
                              onUpdate={onUpdateStory}
                              onDelete={onDeleteStory}
                            />
                          ))}
                        </div>
                      </SortableContext>
                    </DndContext>
                  )}
                </AnimatePresence>
              </div>

              {/* Delete Epic */}
              <div className="mt-6 pt-4 border-t border-border">
                <motion.button
                  onClick={() => setShowDeleteConfirm(true)}
                  className="text-sm text-muted-foreground hover:text-destructive transition-smooth"
                  whileHover={{ x: 2 }}
                  whileTap={{ scale: 0.98 }}
                >
                  Delete Epic
                </motion.button>
              </div>
            </div>
          </div>
        </div>
      </Card>
    </motion.div>

    <ConfirmDialog
      open={showDeleteConfirm}
      onOpenChange={setShowDeleteConfirm}
      title="Delete Epic"
      description={`Are you sure you want to delete "${epic.title}" and all ${epic.stories.length} ${epic.stories.length === 1 ? 'story' : 'stories'} within it? This action cannot be undone.`}
      confirmLabel="Delete"
      onConfirm={handleDelete}
      variant="danger"
    />
    </>
  );
}
