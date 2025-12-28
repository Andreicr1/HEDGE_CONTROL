import React, { createContext, useContext, useState, ReactNode } from 'react';

export type UserRole = 'compras' | 'vendas' | 'financeiro' | 'estoque' | 'admin';

export interface User {
  id: string;
  email: string;
  name: string;
  role: UserRole;
}

interface AuthContextType {
  user: User | null;
  login: (email: string, password: string) => Promise<boolean>;
  logout: () => void;
  isAuthenticated: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// Mock users para demonstração
const mockUsers: User[] = [
  { id: '1', email: 'admin@alcast.com', name: 'Admin User', role: 'admin' },
  { id: '2', email: 'compras@alcast.com', name: 'João Silva', role: 'compras' },
  { id: '3', email: 'vendas@alcast.com', name: 'Maria Santos', role: 'vendas' },
  { id: '4', email: 'financeiro@alcast.com', name: 'Carlos Costa', role: 'financeiro' },
  { id: '5', email: 'estoque@alcast.com', name: 'Ana Oliveira', role: 'estoque' },
];

export const AuthProvider = ({ children }: { children: ReactNode }) => {
  const [user, setUser] = useState<User | null>(null);

  const login = async (email: string, password: string): Promise<boolean> => {
    // Simulação de autenticação
    const foundUser = mockUsers.find(u => u.email === email);
    if (foundUser) {
      setUser(foundUser);
      return true;
    }
    return false;
  };

  const logout = () => {
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, isAuthenticated: !!user }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};
