import client from './client';

export const getRepairs = (status = '') =>
  client.get('/repairs', { params: { status } });

export const createRepair = (data) => client.post('/repairs', data);
export const updateRepair = (id, data) => client.put(`/repairs/${id}`, data);
export const deleteRepair = (id) => client.delete(`/repairs/${id}`);
