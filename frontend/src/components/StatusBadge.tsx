/**
 * StatusBadge component
 */
import { getStatusColor } from '../utils/helpers';

interface StatusBadgeProps {
  status: string;
}

export const StatusBadge = ({ status }: StatusBadgeProps) => {
  return (
    <span className={`px-2 py-1 text-xs font-medium rounded-full ${getStatusColor(status)}`}>
      {status.replace('_', ' ')}
    </span>
  );
};
