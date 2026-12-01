import { useEffect ,useState } from "react";
import { getHealth } from "./services/api";

function App(){
  const [status,setStatus]=useState<string>("checking....");
  
  useEffect(()=>{
    getHealth()
    .then((data)=>setStatus(data.status))
    .catch((error)=>{
      console.error("Health check failed",error);
      setStatus("backend unreachable");
    });
  },[]);

  return(
    <main>
      <h1>DocuMind AI</h1>
      <p>Backend Status : {status}</p>
    </main>
  )
}

export default App;