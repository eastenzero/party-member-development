import { Card, Typography } from 'antd';

interface Props {
  title: string;
  description: string;
}

export default function PlaceholderPage({ title, description }: Props) {
  return (
    <div className="page-container">
      <div className="page-title">{title}</div>
      <Card className="chart-card-wrapper" bordered={false}>
        <Typography.Paragraph style={{ margin: 0, fontSize: 16, color: '#555' }}>
          {description}
        </Typography.Paragraph>
      </Card>
    </div>
  );
}
