USE socket_db;

INSERT INTO
    servico (id, nome, preco)
VALUES
    (1, 'Degradê', 35.00),
    (2, 'Social', 30.00),
    (3, 'Corte na Tesoura', 40.00),
    (4, 'Sobrancelha', 15.00),
    (5, 'Barba', 25.00),
    (6, 'Pigmentação', 50.00),
    (7, 'Nevou', 120.00),
    (8, 'Reflexo', 100.00),
    (9, 'Alisamento', 80.00),
    (10, 'Corte + Barba', 55.00),
    (11, 'Corte + Sobrancelha', 45.00),
    (12, 'Corte + Barba + Sobrancelha', 65.00)
ON DUPLICATE KEY UPDATE
    nome = VALUES(nome),
    preco = VALUES(preco);

INSERT INTO
    barbeiro (id, nome, status)
VALUES
    (1, 'Wild', 'Disponível'),
    (2, 'Alexandre de Moraes', 'Disponível'),
    (3, 'Ximbinha', 'Disponível'),
    (4, 'Cleito Rasta', 'Disponível')
ON DUPLICATE KEY UPDATE
    nome = VALUES(nome);


INSERT INTO
    cliente (nome, telefone)
VALUES
    ('André Souza', '(11) 99999-0101'),
    ('João Pereira', '(11) 99999-0102'),
    ('Carlos Lima', '(11) 99999-0103'),
    ('Marcos Oliveira', '(11) 99999-0104'),
    ('Rafael Costa', '(11) 99999-0105'),
    ('Lucas Almeida', '(11) 99999-0106'),
    ('Pedro Santos', '(11) 99999-0107'),
    ('Bruno Ferreira', '(11) 99999-0108'),
    ('Felipe Rocha', '(11) 99999-0109'),
    ('Thiago Martins', '(11) 99999-0110')
ON DUPLICATE KEY UPDATE
    nome = VALUES(nome);


INSERT INTO
    agendamento (cliente_id, barbeiro_id, servico_id, data_agendamento, horario, pagamento, observacao, status)
VALUES
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0101'), 1, 1, '2026-12-05', '09:00:00', 'PIX_ONLINE', NULL, 'ATENDIDO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0102'), 2, 5, '2026-12-05', '10:00:00', 'APOS_CORTE', NULL, 'ATENDIDO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0103'), 3, 10, '2026-12-05', '11:00:00', 'PIX_ONLINE', 'Prefere máquina 2', 'ATENDIDO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0104'), 1, 2, '2026-12-06', '09:00:00', 'APOS_CORTE', NULL, 'ATENDIDO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0105'), 4, 4, '2026-12-06', '10:00:00', 'PIX_ONLINE', NULL, 'ATENDIDO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0106'), 1, 1, '2026-12-09', '09:00:00', 'APOS_CORTE', NULL, 'AGENDADO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0107'), 2, 12, '2026-12-09', '09:00:00', 'PIX_ONLINE', 'Degradê baixo', 'AGENDADO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0108'), 3, 5, '2026-12-09', '10:00:00', 'APOS_CORTE', NULL, 'AGENDADO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0109'), 4, 3, '2026-12-09', '10:00:00', 'PIX_ONLINE', NULL, 'AGENDADO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0110'), 2, 6, '2026-12-09', '14:00:00', 'APOS_CORTE', NULL, 'AGENDADO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0101'), 3, 11, '2026-12-10', '09:00:00', 'PIX_ONLINE', NULL, 'AGENDADO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0102'), 1, 1, '2026-12-10', '10:00:00', 'APOS_CORTE', NULL, 'AGENDADO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0103'), 4, 5, '2026-12-10', '11:00:00', 'PIX_ONLINE', NULL, 'AGENDADO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0105'), 2, 10, '2026-12-11', '14:00:00', 'APOS_CORTE', NULL, 'AGENDADO'),
    ((SELECT id FROM cliente WHERE telefone = '(11) 99999-0106'), 3, 9, '2026-12-11', '15:00:00', 'PIX_ONLINE', 'Chega 10 min antes', 'AGENDADO')
ON DUPLICATE KEY UPDATE
    cliente_id = VALUES(cliente_id),
    servico_id = VALUES(servico_id),
    pagamento = VALUES(pagamento),
    observacao = VALUES(observacao),
    status = VALUES(status);