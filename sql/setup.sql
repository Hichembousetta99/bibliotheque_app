-- ============================================================
-- BIBLIOTHEQUE INTELLIGENTE - Script de création de la base
-- ============================================================

CREATE DATABASE IF NOT EXISTS bibliotheque CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bibliotheque;

DROP TABLE IF EXISTS livres;

CREATE TABLE livres (
    id_livre           INT AUTO_INCREMENT PRIMARY KEY,
    titre              VARCHAR(255)  NOT NULL,
    auteur             VARCHAR(255)  NOT NULL,
    categorie          VARCHAR(100)  NOT NULL DEFAULT 'Autre',
    annee_publication  INT,
    quantite_disponible INT          NOT NULL DEFAULT 1,
    statut             ENUM('disponible','emprunté','réservé') NOT NULL DEFAULT 'disponible'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- Données d'exemple
-- ============================================================
INSERT INTO livres (titre, auteur, categorie, annee_publication, quantite_disponible, statut) VALUES
('Les Misérables',                  'Victor Hugo',            'Roman',         1862, 3, 'disponible'),
('Notre-Dame de Paris',             'Victor Hugo',            'Roman',         1831, 2, 'disponible'),
('Le Comte de Monte-Cristo',        'Alexandre Dumas',        'Roman',         1844, 4, 'disponible'),
('Madame Bovary',                   'Gustave Flaubert',       'Roman',         1857, 2, 'emprunté'),
('Le Petit Prince',                 'Antoine de Saint-Exupéry','Roman',        1943, 5, 'disponible'),
('L\'Étranger',                    'Albert Camus',           'Roman',         1942, 3, 'disponible'),
('Germinal',                        'Émile Zola',             'Roman',         1885, 2, 'réservé'),
('Candide',                         'Voltaire',               'Philosophie',   1759, 3, 'disponible'),
('Du contrat social',               'Jean-Jacques Rousseau',  'Philosophie',   1762, 2, 'disponible'),
('Discours de la méthode',          'René Descartes',         'Philosophie',   1637, 1, 'disponible'),
('Une brève histoire du temps',     'Stephen Hawking',        'Science',       1988, 3, 'disponible'),
('L\'Univers élégant',              'Brian Greene',           'Science',       1999, 2, 'disponible'),
('La Vie des abeilles',             'Maurice Maeterlinck',    'Science',       1901, 1, 'emprunté'),
('Sapiens',                         'Yuval Noah Harari',      'Histoire',      2011, 4, 'disponible'),
('L\'Art de la guerre',             'Sun Tzu',                'Histoire',      -500, 3, 'disponible'),
('Histoire de France',              'Jules Michelet',         'Histoire',      1833, 2, 'disponible'),
('Clean Code',                      'Robert C. Martin',       'Informatique',  2008, 3, 'disponible'),
('The Pragmatic Programmer',        'Andrew Hunt',            'Informatique',  1999, 2, 'disponible'),
('Introduction aux algorithmes',    'Thomas H. Cormen',       'Informatique',  1990, 2, 'réservé'),
('Python Crash Course',             'Eric Matthes',           'Informatique',  2015, 4, 'disponible'),
('Orgueil et Préjugés',             'Jane Austen',            'Roman',         1813, 3, 'disponible'),
('Jane Eyre',                       'Charlotte Brontë',       'Roman',         1847, 2, 'disponible'),
('1984',                            'George Orwell',          'Roman',         1949, 3, 'disponible'),
('Le Meilleur des mondes',          'Aldous Huxley',          'Roman',         1932, 2, 'emprunté'),
('Harry Potter à l\'école des sorciers','J.K. Rowling',       'Jeunesse',      1997, 5, 'disponible');
