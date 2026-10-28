interface IconProps {
  name: string;
  size: number;
  className?: string;
}

export function Icon({ name, size, className }: IconProps) {
  return <img className={className} src={`/static/img/${name}.svg`} width={size} alt="" />;
}
