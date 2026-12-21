import { useParams } from "react-router-dom";

export const IncidentDetailPage = () => {
  const { id } = useParams<{ id: string }>()
  return <div className="p-6">Incident detail: {id}</div>
}