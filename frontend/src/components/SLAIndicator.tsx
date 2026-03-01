/**
 * SLA Countdown Indicator
 */
import { Clock } from 'lucide-react';
import { getSLAStatus, getSLAColor } from '../utils/helpers';

interface SLAIndicatorProps {
  deadline: string | null;
}

export const SLAIndicator = ({ deadline }: SLAIndicatorProps) => {
  if (!deadline) return null;

  const { status, hoursLeft } = getSLAStatus(deadline);
  const color = getSLAColor(status);

  const displayText = () => {
    if (status === 'overdue') return `${Math.abs(hoursLeft)}h overdue`;
    if (hoursLeft < 24) return `${hoursLeft}h left`;
    const daysLeft = Math.floor(hoursLeft / 24);
    return `${daysLeft}d left`;
  };

  return (
    <div className={`flex items-center gap-1 text-sm ${color}`}>
      <Clock className="w-4 h-4" />
      <span className="font-medium">{displayText()}</span>
    </div>
  );
};
