import {createRoot} from 'react-dom/client'
const root=createRoot(document.getElementById("root")!)
fetch('/api/health').then(r=>r.json()).then(data=>root.render(<main>PersonaLab · {data.status}</main>))
