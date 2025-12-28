import React, { createContext, useContext, useState, ReactNode } from 'react';

export interface PO {
  id: string;
  fornecedor: string;
  produto: string;
  quantidade: number;
  precoUnitario: number;
  total: number;
  status: 'draft' | 'pendente_financeiro' | 'aprovado' | 'rejeitado';
  dataEmissao: string;
  dataEntregaPrevista: string;
  localizacao: string;
  custoMedio: number;
}

export interface SO {
  id: string;
  cliente: string;
  produto: string;
  quantidade: number;
  precoUnitario: number;
  total: number;
  status: 'draft' | 'pendente_financeiro' | 'aprovado' | 'rejeitado';
  dataEmissao: string;
  dataEntregaPrevista: string;
}

export interface RFQ {
  id: string;
  produto: string;
  quantidade: number;
  contrapartes: string[];
  status: 'criado' | 'enviado' | 'recebido' | 'fechado';
  dataCriacao: string;
  quotes: Quote[];
  vencedora?: string;
}

export interface Quote {
  id: string;
  rfqId: string;
  contraparte: string;
  preco: number;
  data: string;
}

export interface Contraparte {
  id: string;
  nome: string;
  tipo: 'banco' | 'corretora';
  cnpj: string;
  contatoPrincipal: string;
  email: string;
  telefone: string;
  endereco: string;
  cidade: string;
  estado: string;
  cep: string;
  limite: number;
  canais: string[];
  status: 'ativo' | 'inativo';
  observacoes?: string;
  dataCadastro: string;
}

export interface Fornecedor {
  id: string;
  nome: string;
  razaoSocial: string;
  cnpj: string;
  inscricaoEstadual?: string;
  contatoPrincipal: string;
  email: string;
  telefone: string;
  endereco: string;
  cidade: string;
  estado: string;
  cep: string;
  produtos: string[];
  limiteCredito: number;
  status: 'ativo' | 'inativo' | 'bloqueado';
  kycStatus: 'pendente' | 'aprovado' | 'reprovado' | 'verificando';
  kycData?: {
    verificadoEm?: string;
    resultado?: string;
    observacoes?: string;
  };
  observacoes?: string;
  dataCadastro: string;
}

export interface LoteEstoque {
  id: string;
  codigo: string;
  produto: string;
  disponivel: number;
  comprometido: number;
  custoMedio: number;
  mtm: number;
  dataChegada: string;
  localizacao: string;
}

interface DataContextType {
  pos: PO[];
  sos: SO[];
  rfqs: RFQ[];
  contrapartes: Contraparte[];
  fornecedores: Fornecedor[];
  estoque: LoteEstoque[];
  addPO: (po: Omit<PO, 'id'>) => void;
  updatePO: (id: string, po: Partial<PO>) => void;
  addSO: (so: Omit<SO, 'id'>) => void;
  updateSO: (id: string, so: Partial<SO>) => void;
  addRFQ: (rfq: Omit<RFQ, 'id'>) => void;
  updateRFQ: (id: string, rfq: Partial<RFQ>) => void;
  addContraparte: (contraparte: Omit<Contraparte, 'id'>) => void;
  addFornecedor: (fornecedor: Omit<Fornecedor, 'id'>) => void;
  updateFornecedor: (id: string, fornecedor: Partial<Fornecedor>) => void;
  updateEstoque: (id: string, lote: Partial<LoteEstoque>) => void;
}

const DataContext = createContext<DataContextType | undefined>(undefined);

export const DataProvider = ({ children }: { children: ReactNode }) => {
  const [pos, setPOs] = useState<PO[]>([
    {
      id: 'PO001',
      fornecedor: 'Fornecedor Alpha',
      produto: 'Cobre',
      quantidade: 1000,
      precoUnitario: 8500,
      total: 8500000,
      status: 'pendente_financeiro',
      dataEmissao: '2025-01-15',
      dataEntregaPrevista: '2025-02-15',
      localizacao: 'Santos/SP',
      custoMedio: 8500,
    },
  ]);

  const [sos, setSOss] = useState<SO[]>([
    {
      id: 'SO001',
      cliente: 'Cliente Beta',
      produto: 'Cobre',
      quantidade: 500,
      precoUnitario: 9000,
      total: 4500000,
      status: 'pendente_financeiro',
      dataEmissao: '2025-01-16',
      dataEntregaPrevista: '2025-03-01',
    },
  ]);

  const [rfqs, setRFQs] = useState<RFQ[]>([
    {
      id: 'RFQ001',
      produto: 'Alumínio',
      quantidade: 2000,
      contrapartes: ['Fornecedor Gamma', 'Fornecedor Delta'],
      status: 'enviado',
      dataCriacao: '2025-01-10',
      quotes: [
        { id: 'Q001', rfqId: 'RFQ001', contraparte: 'Fornecedor Gamma', preco: 3200, data: '2025-01-11' },
        { id: 'Q002', rfqId: 'RFQ001', contraparte: 'Fornecedor Delta', preco: 3150, data: '2025-01-12' },
      ],
    },
  ]);

  const [contrapartes, setContrapartes] = useState<Contraparte[]>([
    { 
      id: 'C001', 
      nome: 'Banco Itaú BBA', 
      tipo: 'banco', 
      cnpj: '17.298.092/0001-30',
      contatoPrincipal: 'João Silva',
      email: 'commodities@itaubba.com',
      telefone: '(11) 3708-8000',
      endereco: 'Av. Brigadeiro Faria Lima, 3400',
      cidade: 'São Paulo',
      estado: 'SP',
      cep: '04538-132',
      limite: 100000000, 
      canais: ['Email', 'Bloomberg', 'Telefone'], 
      status: 'ativo',
      observacoes: 'Principal parceiro para hedge de alumínio',
      dataCadastro: '2024-01-15',
    },
    { 
      id: 'C002', 
      nome: 'XP Investimentos', 
      tipo: 'corretora', 
      cnpj: '02.332.886/0001-04',
      contatoPrincipal: 'Maria Santos',
      email: 'derivativos@xpi.com.br',
      telefone: '(11) 3003-5465',
      endereco: 'Av. Presidente Juscelino Kubitschek, 1909',
      cidade: 'São Paulo',
      estado: 'SP',
      cep: '04543-907',
      limite: 75000000, 
      canais: ['Email', 'WhatsApp', 'Telefone'], 
      status: 'ativo',
      observacoes: 'Boa execução em contratos futuros',
      dataCadastro: '2024-02-20',
    },
    { 
      id: 'C003', 
      nome: 'Bradesco S.A.', 
      tipo: 'banco', 
      cnpj: '60.746.948/0001-12',
      contatoPrincipal: 'Carlos Costa',
      email: 'corporate@bradesco.com.br',
      telefone: '(11) 2178-0000',
      endereco: 'Av. Paulista, 1450',
      cidade: 'São Paulo',
      estado: 'SP',
      cep: '01310-917',
      limite: 120000000, 
      canais: ['Email', 'Bloomberg'], 
      status: 'ativo',
      dataCadastro: '2023-11-10',
    },
  ]);

  const [fornecedores, setFornecedores] = useState<Fornecedor[]>([
    {
      id: 'F001',
      nome: 'Fornecedor Alpha',
      razaoSocial: 'Fornecedor Alpha Ltda.',
      cnpj: '12.345.678/0001-90',
      inscricaoEstadual: '123.456.789.123',
      contatoPrincipal: 'Ana Silva',
      email: 'contato@fornecedoralpha.com',
      telefone: '(11) 1234-5678',
      endereco: 'Rua das Flores, 123',
      cidade: 'São Paulo',
      estado: 'SP',
      cep: '01000-000',
      produtos: ['Cobre'],
      limiteCredito: 10000000,
      status: 'ativo',
      kycStatus: 'aprovado',
      kycData: {
        verificadoEm: '2024-01-01',
        resultado: 'Aprovado',
        observacoes: 'KYC concluído com sucesso',
      },
      observacoes: 'Fornecedor confiável para cobre',
      dataCadastro: '2024-01-01',
    },
    {
      id: 'F002',
      nome: 'Fornecedor Beta',
      razaoSocial: 'Fornecedor Beta Ltda.',
      cnpj: '98.765.432/0001-00',
      inscricaoEstadual: '987.654.321.000',
      contatoPrincipal: 'Carlos Pereira',
      email: 'contato@fornecedorbeta.com',
      telefone: '(11) 8765-4321',
      endereco: 'Avenida Paulista, 456',
      cidade: 'São Paulo',
      estado: 'SP',
      cep: '01000-000',
      produtos: ['Alumínio'],
      limiteCredito: 15000000,
      status: 'ativo',
      kycStatus: 'aprovado',
      kycData: {
        verificadoEm: '2024-01-01',
        resultado: 'Aprovado',
        observacoes: 'KYC concluído com sucesso',
      },
      observacoes: 'Fornecedor confiável para alumínio',
      dataCadastro: '2024-01-01',
    },
  ]);

  const [estoque, setEstoque] = useState<LoteEstoque[]>([
    {
      id: 'L001',
      codigo: 'LOT-CU-001',
      produto: 'Cobre',
      disponivel: 500,
      comprometido: 200,
      custoMedio: 8400,
      mtm: 8600,
      dataChegada: '2025-01-20',
      localizacao: 'Santos/SP',
    },
    {
      id: 'L002',
      codigo: 'LOT-AL-001',
      produto: 'Alumínio',
      disponivel: 1200,
      comprometido: 300,
      custoMedio: 3100,
      mtm: 3250,
      dataChegada: '2025-01-25',
      localizacao: 'Paranaguá/PR',
    },
  ]);

  const addPO = (po: Omit<PO, 'id'>) => {
    const newPO = { ...po, id: `PO${String(pos.length + 1).padStart(3, '0')}` };
    setPOs([...pos, newPO]);
  };

  const updatePO = (id: string, updates: Partial<PO>) => {
    setPOs(pos.map(po => (po.id === id ? { ...po, ...updates } : po)));
  };

  const addSO = (so: Omit<SO, 'id'>) => {
    const newSO = { ...so, id: `SO${String(sos.length + 1).padStart(3, '0')}` };
    setSOss([...sos, newSO]);
  };

  const updateSO = (id: string, updates: Partial<SO>) => {
    setSOss(sos.map(so => (so.id === id ? { ...so, ...updates } : so)));
  };

  const addRFQ = (rfq: Omit<RFQ, 'id'>) => {
    const newRFQ = { ...rfq, id: `RFQ${String(rfqs.length + 1).padStart(3, '0')}`, quotes: [] };
    setRFQs([...rfqs, newRFQ]);
  };

  const updateRFQ = (id: string, updates: Partial<RFQ>) => {
    setRFQs(rfqs.map(rfq => (rfq.id === id ? { ...rfq, ...updates } : rfq)));
  };

  const addContraparte = (contraparte: Omit<Contraparte, 'id'>) => {
    const newContraparte = { ...contraparte, id: `C${String(contrapartes.length + 1).padStart(3, '0')}` };
    setContrapartes([...contrapartes, newContraparte]);
  };

  const addFornecedor = (fornecedor: Omit<Fornecedor, 'id'>) => {
    const newFornecedor = { ...fornecedor, id: `F${String(fornecedores.length + 1).padStart(3, '0')}` };
    setFornecedores([...fornecedores, newFornecedor]);
  };

  const updateFornecedor = (id: string, updates: Partial<Fornecedor>) => {
    setFornecedores(fornecedores.map(fornecedor => (fornecedor.id === id ? { ...fornecedor, ...updates } : fornecedor)));
  };

  const updateEstoque = (id: string, updates: Partial<LoteEstoque>) => {
    setEstoque(estoque.map(lote => (lote.id === id ? { ...lote, ...updates } : lote)));
  };

  return (
    <DataContext.Provider
      value={{
        pos,
        sos,
        rfqs,
        contrapartes,
        fornecedores,
        estoque,
        addPO,
        updatePO,
        addSO,
        updateSO,
        addRFQ,
        updateRFQ,
        addContraparte,
        addFornecedor,
        updateFornecedor,
        updateEstoque,
      }}
    >
      {children}
    </DataContext.Provider>
  );
};

export const useData = () => {
  const context = useContext(DataContext);
  if (!context) {
    throw new Error('useData must be used within DataProvider');
  }
  return context;
};