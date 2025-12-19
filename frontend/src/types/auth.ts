export interface User {
  id: string;
  email: string;
  username: string;
  organization: string;
  organization_id?: string | null;
}

export interface AuthToken {
  access_token: string;
  token_type: string;
  user: User;
}

export interface LoginData {
  email: string;
  password: string;
}

export interface RegisterData {
  username: string;
  email: string;
  password: string;
  organization: string;
}