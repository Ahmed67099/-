import client from './client';

export const getCustomers = (search = '') =>
  client.get('/customers', { params: { search } });

export const createCustomer = (data) => client.post('/customers', data);
export const updateCustomer = (id, data) => client.put(`/customers/${id}`, data);
export const deleteCustomer = (id) => client.delete(`/customers/${id}`);
