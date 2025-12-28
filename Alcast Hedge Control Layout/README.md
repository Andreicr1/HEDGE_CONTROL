# Alcast Hedge Control

Sistema de gestão de Purchase Orders (POs), Sales Orders (SOs), Estoque, RFQs e Mark-to-Market (MTM) para operações de hedge e commodities.

## 🚀 Funcionalidades

### Perfis de Usuário (RBAC)

- **Admin**: Acesso total a todos os módulos
- **Financeiro**: Inbox, RFQs, Contrapartes, MTM, Relatórios e Estoque
- **Compras**: Fornecedores, POs e Estoque
- **Vendas**: Clientes, SOs e Estoque
- **Estoque**: Visualização de lotes

### Módulos Principais

#### 📥 Financeiro - Inbox
- Aprovação/rejeição de POs pendentes
- Aprovação/rejeição de SOs pendentes
- Badge de notificação de pendências no header

#### 📋 Financeiro - RFQs
- Criação de Request for Quotation
- Envio para contrapartes
- Listagem de quotes recebidos
- Seleção de quote vencedora

#### 👥 Financeiro - Contrapartes
- Cadastro de fornecedores e clientes
- Definição de limites de crédito
- Configuração de canais de comunicação

#### 📈 Financeiro - MTM
- Visualização de Mark-to-Market por produto
- Cálculo de P&L (custo médio vs MTM)
- Dashboard com totais consolidados

#### 📊 Financeiro - Relatórios
- Filtros por contraparte, data início e fim
- Exportação em CSV
- Métricas consolidadas

#### 🏭 Compras - Fornecedores
- Lista de fornecedores cadastrados
- Visualização de limites e contatos

#### 📄 Compras - Purchase Orders
- Criação de POs
- Envio para aprovação financeira
- Campos: localização, custo médio, data de chegada

#### 🏪 Vendas - Clientes
- Lista de clientes cadastrados
- Gerenciamento de limites

#### 📄 Vendas - Sales Orders
- Criação de SOs
- Envio para aprovação financeira
- Visão de estoque disponível

#### 📦 Estoque
- Tabela de lotes com código, produto, disponível, comprometido
- Cálculo de custo médio e MTM
- Filtros por produto/local/data
- Exportação CSV

## 🎨 Design

- **Visual Moderno**: Cores corporativas azuis (#0c4a6e) com acentos neutros
- **Responsivo**: Sidebar colapsável em desktop, drawer em mobile
- **Tipografia**: Hierarquia clara com design tokens bem definidos
- **Componentes**: Cards com sombras sutis, bordas suaves (0.5rem)
- **Estados**: Loading, empty, error, hover, focus bem definidos

## 🔐 Autenticação

### Usuários de Demonstração

| Email | Perfil |
|-------|--------|
| admin@alcast.com | Admin |
| financeiro@alcast.com | Financeiro |
| compras@alcast.com | Compras |
| vendas@alcast.com | Vendas |
| estoque@alcast.com | Estoque |

**Senha**: Qualquer senha funciona (demo)

## 🛠️ Tecnologias

- **React 18** com TypeScript
- **React Router** para navegação
- **Tailwind CSS 4** com design tokens
- **Radix UI** para componentes acessíveis
- **Lucide React** para ícones
- **Context API** para gerenciamento de estado

## 📱 Responsividade

- **Desktop**: Sidebar fixa com opção de colapsar
- **Mobile**: Menu drawer com botão flutuante
- **Tablets**: Layout adaptativo

## 🔄 Fluxo de Aprovação

1. Compras/Vendas cria PO/SO (status: draft)
2. Envia para Financeiro (status: pendente_financeiro)
3. Financeiro recebe no Inbox com badge de notificação
4. Financeiro aprova/rejeita (status: aprovado/rejeitado)

## 📈 Próximas Melhorias

- Integração com backend real
- Autenticação JWT
- Websockets para notificações em tempo real
- Gráficos e dashboards com Recharts
- Histórico de alterações e auditoria
- Filtros avançados e paginação
- Upload de documentos
- Multi-idioma (i18n)

## 🚫 Restrições de Segurança

**IMPORTANTE**: Este sistema é para uso interno apenas. Não deve ser usado para coletar PII (Personally Identifiable Information) ou dados sensíveis sem as devidas proteções de segurança e compliance.

---

Desenvolvido para Alcast Hedge Control - Sistema de Gestão de Operações de Hedge
