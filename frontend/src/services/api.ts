import axios from "axios";

const API_BASE_URL=import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

const api=axios.create({baseURL:API_BASE_URL});

export interface HealthResponse{
    status:string;
}

export async function getHealth():Promise<HealthResponse>{
    const response=await api.get<HealthResponse>("/health");
    return response.data;
    
}



