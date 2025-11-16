'use client';

import { Category } from '@/types';

interface FilterControlsProps {
  completedFilter: 'all' | 'active' | 'completed';
  categoryFilter: number | null;
  categories: Category[];
  onCompletedFilterChange: (filter: 'all' | 'active' | 'completed') => void;
  onCategoryFilterChange: (categoryId: number | null) => void;
}

export default function FilterControls({
  completedFilter,
  categoryFilter,
  categories,
  onCompletedFilterChange,
  onCategoryFilterChange,
}: FilterControlsProps) {
  return (
    <div className="rounded-lg border border-gray-200 bg-white p-4 shadow-sm dark:border-gray-700 dark:bg-gray-800">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        {/* Status Filter */}
        <div className="flex items-center gap-2">
          <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
            表示:
          </span>
          <div className="inline-flex rounded-md shadow-sm" role="group">
            <button
              type="button"
              onClick={() => onCompletedFilterChange('all')}
              className={`rounded-l-md border px-4 py-2 text-sm font-medium transition-colors ${
                completedFilter === 'all'
                  ? 'border-primary bg-primary text-white'
                  : 'border-gray-300 bg-white text-gray-700 hover:bg-gray-50 dark:border-gray-600 dark:bg-gray-700 dark:text-gray-300 dark:hover:bg-gray-600'
              }`}
            >
              すべて
            </button>
            <button
              type="button"
              onClick={() => onCompletedFilterChange('active')}
              className={`border-y border-r px-4 py-2 text-sm font-medium transition-colors ${
                completedFilter === 'active'
                  ? 'border-primary bg-primary text-white'
                  : 'border-gray-300 bg-white text-gray-700 hover:bg-gray-50 dark:border-gray-600 dark:bg-gray-700 dark:text-gray-300 dark:hover:bg-gray-600'
              }`}
            >
              未完了
            </button>
            <button
              type="button"
              onClick={() => onCompletedFilterChange('completed')}
              className={`rounded-r-md border-y border-r px-4 py-2 text-sm font-medium transition-colors ${
                completedFilter === 'completed'
                  ? 'border-primary bg-primary text-white'
                  : 'border-gray-300 bg-white text-gray-700 hover:bg-gray-50 dark:border-gray-600 dark:bg-gray-700 dark:text-gray-300 dark:hover:bg-gray-600'
              }`}
            >
              完了
            </button>
          </div>
        </div>

        {/* Category Filter */}
        <div className="flex items-center gap-2">
          <span className="text-sm font-medium text-gray-700 dark:text-gray-300">
            カテゴリ:
          </span>
          <select
            value={categoryFilter ?? ''}
            onChange={(e) =>
              onCategoryFilterChange(e.target.value ? Number(e.target.value) : null)
            }
            className="rounded-md border border-gray-300 px-3 py-2 text-sm text-gray-900 focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary dark:border-gray-600 dark:bg-gray-700 dark:text-gray-100"
          >
            <option value="">すべてのカテゴリ</option>
            {categories.map((category) => (
              <option key={category.id} value={category.id}>
                {category.name}
              </option>
            ))}
          </select>
        </div>
      </div>
    </div>
  );
}
