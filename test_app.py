import unittest

class TestEduQuery(unittest.TestCase):
    def test_embeddings_load(self):
        """Verifica che il caricamento degli embeddings funzioni correttamente."""
        # Proviamo ad importare la funzione helper da app.py
        from app import get_embeddings
        
        embeddings = get_embeddings()
        self.assertIsNotNone(embeddings, "Gli embeddings non dovrebbero essere None")

if __name__ == "__main__":
    unittest.main()
