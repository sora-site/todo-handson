'use client';

import { useEffect, useState, useMemo } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth';
import { todoApi, categoryApi } from '@/lib/api';
import { Todo, Category } from '@/types';
import TodoList from '@/components/todos/TodoList';
import TodoForm from '@/components/todos/TodoForm';
import CategoryManager from '@/components/todos/CategoryManager';
import FilterControls from '@/components/todos/FilterControls';

export default function DashboardPage() {
  const router = useRouter();
  const { user, loading: authLoading, logout, isAuthenticated } = useAuth();

  // State
  const [todos, setTodos] = useState<Todo[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Modal state
  const [isTodoFormOpen, setIsTodoFormOpen] = useState(false);
  const [isCategoryManagerOpen, setIsCategoryManagerOpen] = useState(false);
  const [editingTodo, setEditingTodo] = useState<Todo | null>(null);

  // Filter state
  const [completedFilter, setCompletedFilter] = useState<'all' | 'active' | 'completed'>('all');
  const [categoryFilter, setCategoryFilter] = useState<number | null>(null);

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push('/login');
    }
  }, [isAuthenticated, authLoading, router]);

  // Load todos and categories
  useEffect(() => {
    if (user) {
      loadData();
    }
  }, [user]);

  const loadData = async () => {
    try {
      setLoading(true);
      setError('');
      const [todosData, categoriesData] = await Promise.all([
        todoApi.getTodos(),
        categoryApi.getCategories(),
      ]);
      setTodos(todosData);
      setCategories(categoriesData);
    } catch (err: any) {
      setError('データの読み込みに失敗しました');
      console.error('Failed to load data:', err);
    } finally {
      setLoading(false);
    }
  };

  // Filter todos
  const filteredTodos = useMemo(() => {
    return todos.filter((todo) => {
      // Completed filter
      if (completedFilter === 'active' && todo.completed) return false;
      if (completedFilter === 'completed' && !todo.completed) return false;

      // Category filter
      if (categoryFilter !== null && todo.category_id !== categoryFilter) return false;

      return true;
    });
  }, [todos, completedFilter, categoryFilter]);

  // Calculate statistics
  const stats = useMemo(() => {
    const total = todos.length;
    const completed = todos.filter((t) => t.completed).length;
    const active = total - completed;
    return { total, completed, active };
  }, [todos]);

  // Todo handlers
  const handleCreateTodo = async (data: {
    title: string;
    description?: string;
    category_id?: number;
  }) => {
    try {
      const newTodo = await todoApi.createTodo(data);
      setTodos([...todos, newTodo]);
      setIsTodoFormOpen(false);
    } catch (err: any) {
      setError('ToDoの作成に失敗しました');
      console.error('Failed to create todo:', err);
    }
  };

  const handleUpdateTodo = async (data: {
    title: string;
    description?: string;
    category_id?: number;
  }) => {
    if (!editingTodo) return;

    try {
      const updatedTodo = await todoApi.updateTodo(editingTodo.id, data);
      setTodos(todos.map((t) => (t.id === editingTodo.id ? updatedTodo : t)));
      setIsTodoFormOpen(false);
      setEditingTodo(null);
    } catch (err: any) {
      setError('ToDoの更新に失敗しました');
      console.error('Failed to update todo:', err);
    }
  };

  const handleToggleTodo = async (id: number) => {
    try {
      const todo = todos.find((t) => t.id === id);
      if (!todo) return;

      const updatedTodo = await todoApi.updateTodo(id, {
        completed: !todo.completed,
      });
      setTodos(todos.map((t) => (t.id === id ? updatedTodo : t)));
    } catch (err: any) {
      setError('ToDoの更新に失敗しました');
      console.error('Failed to toggle todo:', err);
    }
  };

  const handleDeleteTodo = async (id: number) => {
    if (!confirm('このToDoを削除しますか？')) return;

    try {
      await todoApi.deleteTodo(id);
      setTodos(todos.filter((t) => t.id !== id));
    } catch (err: any) {
      setError('ToDoの削除に失敗しました');
      console.error('Failed to delete todo:', err);
    }
  };

  const handleEditTodo = (todo: Todo) => {
    setEditingTodo(todo);
    setIsTodoFormOpen(true);
  };

  // Category handlers
  const handleCreateCategory = async (data: { name: string; color: string }) => {
    try {
      const newCategory = await categoryApi.createCategory(data);
      setCategories([...categories, newCategory]);
    } catch (err: any) {
      setError('カテゴリの作成に失敗しました');
      console.error('Failed to create category:', err);
    }
  };

  const handleUpdateCategory = async (
    id: number,
    data: { name: string; color: string }
  ) => {
    try {
      const updatedCategory = await categoryApi.updateCategory(id, data);
      setCategories(categories.map((c) => (c.id === id ? updatedCategory : c)));
    } catch (err: any) {
      setError('カテゴリの更新に失敗しました');
      console.error('Failed to update category:', err);
    }
  };

  const handleDeleteCategory = async (id: number) => {
    if (!confirm('このカテゴリを削除しますか？')) return;

    try {
      await categoryApi.deleteCategory(id);
      setCategories(categories.filter((c) => c.id !== id));
      // Reload todos to reflect the category removal
      await loadData();
    } catch (err: any) {
      setError('カテゴリの削除に失敗しました');
      console.error('Failed to delete category:', err);
    }
  };

  if (authLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-gray-600">読み込み中...</p>
      </div>
    );
  }

  if (!user) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <header className="bg-white shadow dark:bg-gray-800">
        <div className="mx-auto max-w-7xl px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold text-gray-900 dark:text-gray-100">
              Todo App
            </h1>
            <div className="flex items-center gap-4">
              <span className="text-sm text-gray-600 dark:text-gray-400">
                {user.username}
              </span>
              <button
                onClick={logout}
                className="rounded-md bg-gray-200 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-300 dark:bg-gray-700 dark:text-gray-300 dark:hover:bg-gray-600"
              >
                ログアウト
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        {error && (
          <div className="mb-4 rounded-md bg-red-50 p-4 dark:bg-red-900/20">
            <p className="text-sm text-red-800 dark:text-red-400">{error}</p>
          </div>
        )}

        {/* Statistics */}
        <div className="mb-6 grid gap-4 sm:grid-cols-3">
          <div className="rounded-lg border border-gray-200 bg-white p-4 shadow-sm dark:border-gray-700 dark:bg-gray-800">
            <h3 className="font-medium text-gray-900 dark:text-gray-100">合計</h3>
            <p className="mt-2 text-3xl font-bold text-primary">{stats.total}</p>
          </div>
          <div className="rounded-lg border border-gray-200 bg-white p-4 shadow-sm dark:border-gray-700 dark:bg-gray-800">
            <h3 className="font-medium text-gray-900 dark:text-gray-100">完了</h3>
            <p className="mt-2 text-3xl font-bold text-green-600">
              {stats.completed}
            </p>
          </div>
          <div className="rounded-lg border border-gray-200 bg-white p-4 shadow-sm dark:border-gray-700 dark:bg-gray-800">
            <h3 className="font-medium text-gray-900 dark:text-gray-100">未完了</h3>
            <p className="mt-2 text-3xl font-bold text-yellow-600">
              {stats.active}
            </p>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="mb-4 flex items-center gap-3">
          <button
            onClick={() => {
              setEditingTodo(null);
              setIsTodoFormOpen(true);
            }}
            className="inline-flex items-center rounded-md bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 dark:bg-blue-600 dark:hover:bg-blue-700"
          >
            <svg
              className="mr-2 h-5 w-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M12 4v16m8-8H4"
              />
            </svg>
            新しいToDoを作成
          </button>
          <button
            onClick={() => setIsCategoryManagerOpen(true)}
            className="inline-flex items-center rounded-md border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-gray-500 focus:ring-offset-2 dark:border-gray-600 dark:bg-gray-800 dark:text-gray-300 dark:hover:bg-gray-700"
          >
            <svg
              className="mr-2 h-5 w-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M7 7h.01M7 3h5c.512 0 1.024.195 1.414.586l7 7a2 2 0 010 2.828l-7 7a2 2 0 01-2.828 0l-7-7A1.994 1.994 0 013 12V7a4 4 0 014-4z"
              />
            </svg>
            カテゴリ管理
          </button>
        </div>

        {/* Filter Controls */}
        <div className="mb-6">
          <FilterControls
            completedFilter={completedFilter}
            categoryFilter={categoryFilter}
            categories={categories}
            onCompletedFilterChange={setCompletedFilter}
            onCategoryFilterChange={setCategoryFilter}
          />
        </div>

        {/* Todo List */}
        <TodoList
          todos={filteredTodos}
          categories={categories}
          onToggle={handleToggleTodo}
          onEdit={handleEditTodo}
          onDelete={handleDeleteTodo}
          loading={loading}
        />
      </main>

      {/* Modals */}
      <TodoForm
        todo={editingTodo}
        categories={categories}
        onSubmit={editingTodo ? handleUpdateTodo : handleCreateTodo}
        onCancel={() => {
          setIsTodoFormOpen(false);
          setEditingTodo(null);
        }}
        isOpen={isTodoFormOpen}
      />

      <CategoryManager
        categories={categories}
        onCreateCategory={handleCreateCategory}
        onUpdateCategory={handleUpdateCategory}
        onDeleteCategory={handleDeleteCategory}
        isOpen={isCategoryManagerOpen}
        onClose={() => setIsCategoryManagerOpen(false)}
      />
    </div>
  );
}
