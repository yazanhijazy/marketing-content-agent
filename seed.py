from engine import *
if __name__=="__main__":
    for i,b in enumerate(samples):
        cid="demo"+str(i+1)
        with closing(connection()) as db:
            if db.execute("SELECT 1 FROM versions WHERE campaign=?",(cid,)).fetchone():
                continue
        print(cid,flush=True)
        try:
            save(cid,0,generate(cid,b))
        except Failure as error:
            print(error,flush=True)
