import unittest
from math import comb
from itertools import combinations
from ramsey import (aristas,contar,barrido_completo,generadores,bicirculante,
                    objetivos,cartografia,vecinos,testigo,frente)

class TestRamsey(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=cartografia()
        cls.r5=barrido_completo(5)
        cls.r6=barrido_completo(6)

    def test_completo_y_vacio(self):
        for n in (3,5,6):
            self.assertEqual(contar(n,()),(0,comb(n,3),(comb(n-1,2),)*n))
            self.assertEqual(contar(n,aristas(n)),(comb(n,3),0,(comb(n-1,2),)*n))

    def test_cinco_ciclo(self):
        cycle={(0,1),(1,2),(2,3),(3,4),(0,4)}
        self.assertEqual(contar(5,cycle),(0,0,(0,)*5))

    def test_enumeracion_5_y_6(self):
        self.assertEqual(self.r5["configuraciones"],1024)
        self.assertEqual(self.r5["sin_triangulos_monocromaticos"],12)
        self.assertEqual(self.r6["configuraciones"],32768)
        self.assertEqual(self.r6["sin_triangulos_monocromaticos"],0)
        self.assertEqual(self.r6["minimo"],2)
        for r in (self.r5,self.r6):
            self.assertEqual(sum(r["histograma"].values()),r["configuraciones"])

    def test_recuento_por_oraculo_sets(self):
        # Contraste del barrido con la función independiente basada en conjuntos.
        n=5;edges=aristas(n);hist={}
        for mask in range(1<<len(edges)):
            r,b,_=contar(n,{e for i,e in enumerate(edges) if mask>>i&1})
            hist[r+b]=hist.get(r+b,0)+1
        self.assertEqual(hist,self.r5["histograma"])

    def test_particion_y_simetria_bicirculante(self):
        for m in (3,4,5):
            gs=generadores(m)
            bloques=[bicirculante(m,1<<i) for i in range(len(gs))]
            self.assertEqual(set.union(*map(set,bloques)),set(aristas(2*m)))
            self.assertEqual(sum(map(len,bloques)),comb(2*m,2))
            for bloque in bloques:
                def rot(i):return (i//m)*m+(i+1)%m
                self.assertEqual({tuple(sorted((rot(i),rot(j)))) for i,j in bloque},bloque)

    def test_complemento(self):
        m=5;all_edges=set(aristas(2*m));bits=len(generadores(m))
        for mask in range(1<<bits):
            e=bicirculante(m,mask);c=bicirculante(m,mask^((1<<bits)-1))
            self.assertEqual(c,all_edges-e)
            r,b,v=contar(2*m,e);rr,bb,vv=contar(2*m,c)
            self.assertEqual((r,b,v),(bb,rr,vv))
            self.assertEqual(sum(v),3*(r+b))
            self.assertEqual(len(set(v[:m])),1)
            self.assertEqual(len(set(v[m:])),1)

    def test_barrido_sin_duplicados(self):
        m=5
        self.assertEqual(len(self.rows),512)
        self.assertEqual(len(set(bicirculante(m,r["mask"]) for r in self.rows)),512)
        self.assertEqual(min(r["mono"] for r in self.rows),20)

    def test_vecindad(self):
        for i in range(512):
            self.assertEqual(len(set(vecinos(i,9))),9)
            for j in vecinos(i,9):
                self.assertEqual((i^j).bit_count(),1)
                self.assertIn(i,vecinos(j,9))

    def test_tradeoff(self):
        a,b=testigo(self.rows,9)
        self.assertEqual((a["mask"],b["mask"]),(53,55))
        self.assertEqual((a["vertices_fuera"],a["exceso"]),(10,10))
        self.assertEqual((b["vertices_fuera"],b["exceso"]),(5,25))
        self.assertEqual((a["mono"],b["mono"]),(20,25))

    def test_frente(self):
        f=frente(self.rows)
        pairs={(r["vertices_fuera"],r["exceso"]) for r in self.rows}
        self.assertTrue(f)
        for p in f:
            self.assertIn(p,pairs)
            self.assertFalse(any(q!=p and q[0]<=p[0] and q[1]<=p[1] for q in pairs))
        for p in pairs:
            self.assertTrue(any(q[0]<=p[0] and q[1]<=p[1] for q in f))

    def test_invalidos(self):
        for call in (lambda:barrido_completo(7),lambda:bicirculante(5,512),
                     lambda:objetivos([1,2],-1),lambda:contar(3,{(2,1)}),
                     lambda:generadores(1)):
            with self.assertRaises(ValueError):call()

if __name__=="__main__":
    unittest.main()
