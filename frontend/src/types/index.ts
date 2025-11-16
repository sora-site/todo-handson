// User types
export interface User {
  id: number;
  email: string;
  username: string;
  is_active: boolean;
  created_at: string;
}

export interface UserCreate {
  email: string;
  username: string;
  password: string;
}

export interface UserLogin {
  username: string; // OAuth2 uses 'username' field for email
  password: string;
}

// Category types
export interface Category {
  id: number;
  name: string;
  color: string | null;
  user_id: number;
  created_at: string;
}

export interface CategoryCreate {
  name: string;
  color?: string;
}

export interface CategoryUpdate {
  name?: string;
  color?: string;
}

// Todo types
export interface Todo {
  id: number;
  title: string;
  description: string | null;
  completed: boolean;
  category_id: number | null;
  user_id: number;
  created_at: string;
  updated_at: string;
  category: Category | null;
}

export interface TodoCreate {
  title: string;
  description?: string;
  completed?: boolean;
  category_id?: number;
}

export interface TodoUpdate {
  title?: string;
  description?: string;
  completed?: boolean;
  category_id?: number;
}

export interface TodoStats {
  total: number;
  completed: number;
  pending: number;
}

// Auth types
export interface AuthToken {
  access_token: string;
  token_type: string;
}

export interface ApiError {
  detail: string;
}
